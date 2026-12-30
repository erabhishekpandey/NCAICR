import sys

from django.contrib.auth.models import User
from django.core.management import BaseCommand


class Command(BaseCommand):
    help = "Exit with 0 if an owner login exists, and 1 if not. Used by install.sh."

    def handle(self, **options):
        sys.exit(0 if User.objects.filter(is_superuser=True).exists() else 1)
