from django.apps import AppConfig


class AiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.ai'
    verbose_name = 'AI Workshop Assistant'

    def ready(self):
        """Import signal handlers when app is ready."""
        try:
            import apps.ai.signals  # noqa
        except ImportError:
            pass