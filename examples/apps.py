from django.apps import AppConfig


class ExamplesConfig(AppConfig):
    name = "examples"

    def ready(self):
        from . import signals  # Register the post_save receiver at startup.
