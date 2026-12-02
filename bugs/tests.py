from django.test import TestCase
from django.urls import reverse

from .models import Bug


class BugTrackerTests(TestCase):
    def test_login_page_renders(self):
        response = self.client.get(reverse('login'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Welcome back!')
        self.assertContains(response, 'name="username"')

    def test_registration_page_renders(self):
        response = self.client.get(reverse('register'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Create your free account')
        self.assertContains(response, 'name="password1"')

    def test_logout_redirects_to_login(self):
        from django.contrib.auth.models import User

        user = User.objects.create_user(username='logout-user', password='test-password')
        self.client.force_login(user)

        response = self.client.get(reverse('logout'))

        self.assertRedirects(response, reverse('login'))

    def test_dashboard_shows_smart_triage_for_authenticated_user(self):
        from django.contrib.auth.models import User

        user = User.objects.create_user(username='dashboard-user', password='test-password')
        Bug.objects.create(
            title='Urgent unassigned issue',
            description='Needs triage',
            priority='high',
            status='open',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Smart triage')
        self.assertContains(response, '1 high-priority issue(s) still active')
        self.assertContains(response, '1 active issue(s) need an owner')

    def test_dashboard_renders_when_no_bugs_exist(self):
        from django.contrib.auth.models import User

        user = User.objects.create_user(username='empty-dashboard-user', password='test-password')
        self.client.force_login(user)

        response = self.client.get(reverse('dashboard'), HTTP_HOST='localhost')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dashboard | Smart Bug Tracker')
        self.assertContains(response, 'No urgent triage signals right now')

    def test_create_bug_from_post_normalizes_priority(self):
        response = self.client.post(
            reverse('bug_list'),
            {
                'title': 'Login issue',
                'description': 'Users cannot sign in',
                'priority': 'High',
            },
        )

        self.assertEqual(response.status_code, 302)
        bug = Bug.objects.get(title='Login issue')
        self.assertEqual(bug.priority, 'high')
        self.assertEqual(bug.status, 'open')

    def test_bug_list_page_renders_bug_cards(self):
        Bug.objects.create(
            title='Database error',
            description='Backup job failed',
            priority='medium',
            status='in_progress',
        )

        response = self.client.get(reverse('bug_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Database error')
        self.assertContains(response, 'In Progress')
