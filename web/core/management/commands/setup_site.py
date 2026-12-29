"""Prepare the database: tables, first content and, if asked, the first owner.

Safe to run on every deploy. First content is only added to an empty site."""
import json
import os

from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.files import File
from django.core.management import BaseCommand, CommandError, call_command
from django.db import transaction

from core import agri, first_content as content
from core import models as m
from core.services import shrink_photo


class Command(BaseCommand):
    help = __doc__

    def handle(self, **options):
        call_command("migrate", interactive=False, verbosity=0)
        call_command("createcachetable", verbosity=0)
        call_command("clearsessions", verbosity=0)
        if not m.SiteSettings.objects.exists():
            with transaction.atomic():
                self.add_content()
            self.stdout.write("Added the first content.")
        self.add_owner()
        self.stdout.write(self.style.SUCCESS("The site is ready."))

    def add_owner(self):
        name, password = os.environ.get("OWNER_USERNAME"), os.environ.get("OWNER_PASSWORD")
        if not name or not password or User.objects.filter(is_superuser=True).exists():
            return
        try:
            validate_password(password)
        except ValidationError as exc:
            raise CommandError("OWNER_PASSWORD: " + " ".join(exc.messages)) from exc
        User.objects.create_superuser(name, os.environ.get("OWNER_EMAIL", ""), password)
        self.stdout.write(f"Created the owner login “{name}”.")

    def add_content(self):
        m.SiteSettings.objects.create(**content.SETTINGS)
        for model, rows in content.ROWS:
            for order, row in enumerate(rows, 1):
                if any(f.name == "order" for f in model._meta.fields):
                    row = {"order": order, **row}
                model.objects.create(**row)
        for order, (name, role, group, photo) in enumerate(content.TEAM, 1):
            member = m.TeamMember(name=name, role=role, group=group, order=order)
            if photo:
                with open(settings.REPO_DIR / "assets" / "team" / photo, "rb") as handle:
                    small = shrink_photo(File(handle, name=photo), longest=900)
                member.photo.save(small.name, small, save=False)
            member.save()
        for title, summary, file in content.WORKSHEETS:
            with open(settings.REPO_DIR / "guides" / file, "rb") as handle:
                m.Resource(title=title, summary=summary).file.save(file, File(handle), save=True)
        data = json.loads((agri.DATA / "crops.json").read_text(encoding="utf-8"))
        for crop, nepali, kind, zone, sow, harvest, note, source in data["windows"]:
            sow_from, sow_to = map(int, sow.split("-"))
            harvest_from, harvest_to = map(int, harvest.split("-")) if harvest else (None, None)
            name, link = data["sources"][source]
            m.CropWindow.objects.create(
                crop=crop, crop_nepali=nepali, kind=kind, zone=zone, sow_from=sow_from, sow_to=sow_to,
                harvest_from=harvest_from, harvest_to=harvest_to, note=note, source_name=name, source_link=link,
            )
