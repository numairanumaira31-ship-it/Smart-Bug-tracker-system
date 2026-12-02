from itertools import product

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from bugs.models import Bug


COMPONENTS = (
    'Sign-in flow',
    'Bug report form',
    'Dashboard charts',
    'Issue search',
    'Issue filters',
    'Comment thread',
    'Assignee picker',
    'Notifications',
    'Responsive layout',
    'API sync',
)

SYMPTOMS = (
    'shows a blank screen after valid input is submitted',
    'does not preserve changes after a page refresh',
    'takes too long to load on a slow connection',
    'returns an incorrect result when a field is empty',
    'displays stale information until the page is reloaded',
    'does not show a helpful message after a network error',
    'truncates long text instead of wrapping it',
    'allows duplicate submissions after a rapid double-click',
    'does not match the selected sort order',
    'loses the current filter when navigating back',
)

STATUSES = ('open', 'open', 'in_progress', 'in_progress', 'closed')
PRIORITIES = ('low', 'medium', 'medium', 'high')


class Command(BaseCommand):
    help = 'Add demo bug reports until the database contains the requested total.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--count',
            type=int,
            default=100,
            help='Target total number of bugs in the database (default: 100).',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        target_count = options['count']
        if target_count < 0:
            raise CommandError('--count must be zero or greater.')

        missing_count = target_count - Bug.objects.count()
        if missing_count <= 0:
            self.stdout.write(self.style.SUCCESS('No demo bugs needed; target already met.'))
            return

        existing_titles = set(
            Bug.objects.filter(title__startswith='[Demo] ').values_list('title', flat=True)
        )
        candidates = []
        for index, (component, symptom) in enumerate(product(COMPONENTS, SYMPTOMS)):
            title = f'[Demo] {component}: {symptom}'
            if title in existing_titles:
                continue
            candidates.append(Bug(
                title=title,
                description=(
                    f'Reproduction notes: {symptom.capitalize()} in {component.lower()}. '
                    'Verify the behavior and confirm the fix across supported browsers.'
                ),
                status=STATUSES[index % len(STATUSES)],
                priority=PRIORITIES[index % len(PRIORITIES)],
            ))
            if len(candidates) == missing_count:
                break

        if len(candidates) < missing_count:
            raise CommandError(
                f'Only {len(candidates)} unused demo reports are available; '
                f'{missing_count} are needed.'
            )

        Bug.objects.bulk_create(candidates)
        self.stdout.write(self.style.SUCCESS(
            f'Added {len(candidates)} demo bug reports. Total bugs: {Bug.objects.count()}.'
        ))
