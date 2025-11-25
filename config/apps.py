from django.apps import AppConfig


class ConfigConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "config"
    def import_models(self):
        super().import_models()
        from . import models

    def ready(self):        
        import config.signals
