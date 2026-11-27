from django.core.management import call_command
from django.core.management.base import BaseCommand

from blog.models import Post


class Command(BaseCommand):
    help = "Load the bundled articles once, when the hosted database is empty."

    def handle(self, *args, **options):
        if Post.objects.exists():
            self.stdout.write("Articles are already in the database.")
            return
        call_command("loaddata", "initial")
        self.stdout.write(self.style.SUCCESS("Loaded the bundled articles."))
