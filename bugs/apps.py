from django.apps import AppConfig


class BugsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'bugs'

    def ready(self):
        from django.contrib.auth import get_user_model
        from django.db.utils import OperationalError

        try:
            User = get_user_model()
            if not User.objects.filter(username='admin').exists():
                User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        except OperationalError:
            pass
