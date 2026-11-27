from django.apps import AppConfig


class BlogConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "blog"
    verbose_name = "Blog"

    def ready(self):
        from django.conf import settings

        database_name = str(settings.DATABASES["default"].get("NAME", ""))
        if "immutable=1" not in database_name:
            return
        from django.contrib.auth.models import update_last_login
        from django.contrib.auth.signals import user_logged_in

        # The bundled database is read-only, so recording last_login crashes sign-in.
        user_logged_in.disconnect(update_last_login, dispatch_uid="update_last_login")
