import calendar
import os
import secrets

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class PrivateStorage(FileSystemStorage):
    """CVs live outside the public media folder and are served to staff only."""

    @property
    def base_location(self):
        return settings.PRIVATE_ROOT

    @property
    def location(self):
        return os.path.abspath(self.base_location)


def private_storage():
    return PrivateStorage()


class Picture(models.TextChoices):
    """Drawings in static/art, used when there is no photo."""
    TOOLS = "tools", "Phone in a field"
    SOLAR = "solar", "Solar pump"
    MULCH = "mulch", "Vegetable beds"
    CALENDAR = "calendar", "Farmers with a crop calendar"
    OFFICE = "office", "Our office"
    PLOTS = "plots", "Two watered plots"
    TERAI = "zone-terai", "Terai fields"
    MIDHILL = "zone-midhill", "Hill terraces"
    HIGHHILL = "zone-highhill", "Mountain orchard"


class Icon(models.TextChoices):
    TRACTOR = "tractor", "Tractor"
    SHIELD = "shield", "Protected plant"
    SOIL = "soil", "Soil and water"
    RESEARCH = "research", "Research"
    SHOP = "shop", "Farm business"
    PEOPLE = "people", "People"
    DATA = "data", "Chart"
    WATER = "water", "Irrigation"
    RAIN = "rain", "Weather"
    SOLAR = "solar", "Solar energy"
    CALENDAR = "calendar", "Calendar"
    BAG = "bag", "Fertiliser bag"
    CHAT = "chat", "Conversation"


class Published(models.QuerySet):
    def public(self):
        return self.filter(is_published=True)


class Content(models.Model):
    """Anything staff add in the panel and can show or hide."""

    is_published = models.BooleanField(
        "Show on the website", default=True, help_text="Untick to keep it as a draft."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = Published.as_manager()

    class Meta:
        abstract = True


class SlugMixin(models.Model):
    slug = models.SlugField(max_length=90, unique=True, editable=False)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:70] or "item"
            slug, n = base, 2
            while type(self).objects.filter(slug=slug).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)


class SiteSettings(models.Model):
    """One row. Edited under Panel > Website settings."""

    name = models.CharField(max_length=120)
    name_nepali = models.CharField("Name in Nepali", max_length=120, blank=True)
    short_name = models.CharField(max_length=20, default="NCAICR")
    headline = models.CharField("Home page headline", max_length=120)
    intro = models.TextField("Home page introduction", max_length=400)
    about = models.TextField("About text", help_text="Shown on the About page.")
    lab_intro = models.TextField("Research lab introduction")
    notice = models.CharField(
        "Notice bar", max_length=160, blank=True,
        help_text="A short announcement at the top of every page. Leave empty for none.",
    )
    notice_link = models.URLField("Notice bar link", blank=True)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    address = models.CharField(max_length=160)
    office_hours = models.CharField(max_length=100, blank=True)
    facebook = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    linkedin = models.URLField("LinkedIn", blank=True)
    youtube = models.URLField("YouTube", blank=True)

    def __str__(self):
        return "Website settings"

    @property
    def socials(self):
        names = ("facebook", "instagram", "linkedin", "youtube")
        return [(n.capitalize(), getattr(self, n)) for n in names if getattr(self, n)]


class FocusArea(Content):
    title = models.CharField(max_length=80)
    text = models.TextField(max_length=600)
    icon = models.CharField(max_length=20, choices=Icon, default=Icon.SHIELD)
    order = models.PositiveSmallIntegerField(default=0, help_text="Lower numbers come first.")

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class TeamMember(Content):
    class Group(models.TextChoices):
        COMMITTEE = "committee", "Executive committee"
        STAFF = "staff", "Executive team"
        LAB = "lab", "Research lab"
        ADVISER = "adviser", "Advisers"

    name = models.CharField(max_length=80)
    role = models.CharField(max_length=80)
    group = models.CharField(max_length=12, choices=Group, default=Group.COMMITTEE)
    photo = models.ImageField(upload_to="team/", blank=True)
    bio = models.TextField(max_length=800, blank=True)
    link = models.URLField("Profile link", blank=True, help_text="LinkedIn or a personal page.")
    order = models.PositiveSmallIntegerField(default=0, help_text="Lower numbers come first.")

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.name

    @property
    def initials(self):
        words = [w for w in self.name.split() if not w.endswith(".")]
        return (words[0][0] + words[-1][0]).upper() if words else "?"


class Project(SlugMixin, Content):
    class Status(models.TextChoices):
        PROPOSED = "proposed", "Proposed"
        ONGOING = "ongoing", "Ongoing"
        COMPLETED = "completed", "Completed"

    title = models.CharField(max_length=120)
    status = models.CharField(max_length=10, choices=Status, default=Status.PROPOSED)
    summary = models.TextField(max_length=300)
    body = models.TextField("Full description", blank=True)
    photo = models.ImageField(upload_to="projects/", blank=True)
    picture = models.CharField("Drawing", max_length=20, choices=Picture, default=Picture.MIDHILL,
                               help_text="Shown when there is no photo.")
    location = models.CharField(max_length=100, blank=True)
    partners = models.CharField(max_length=200, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    order = models.PositiveSmallIntegerField(default=0, help_text="Lower numbers come first.")

    class Meta:
        ordering = ["order", "-id"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("project", args=[self.slug])


class Post(SlugMixin, Content):
    class Kind(models.TextChoices):
        NEWS = "news", "News"
        ARTICLE = "article", "Article"
        PRESS = "press", "Press release"

    title = models.CharField(max_length=140)
    kind = models.CharField("Type", max_length=8, choices=Kind, default=Kind.NEWS)
    body = models.TextField("Text")
    photo = models.ImageField(upload_to="posts/", blank=True)
    picture = models.CharField("Drawing", max_length=20, choices=Picture, default=Picture.TERAI,
                               help_text="Shown when there is no photo.")
    date = models.DateField(default=timezone.localdate)
    author = models.CharField(max_length=80, blank=True)

    class Meta:
        ordering = ["-date", "-id"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("post", args=[self.slug])


class Event(SlugMixin, Content):
    title = models.CharField(max_length=140)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField(null=True, blank=True)
    location = models.CharField(max_length=140)
    body = models.TextField("Details")
    photo = models.ImageField(upload_to="events/", blank=True)
    signup_link = models.URLField(blank=True)

    class Meta:
        ordering = ["-starts_at"]

    def __str__(self):
        return self.title


class Resource(Content):
    title = models.CharField(max_length=140)
    summary = models.TextField(max_length=300)
    file = models.FileField("PDF file", upload_to="resources/", blank=True)
    link = models.URLField("Or a link", blank=True)
    date = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ["-date", "id"]

    def __str__(self):
        return self.title

    @property
    def url(self):
        return self.file.url if self.file else self.link


class Partner(Content):
    name = models.CharField(max_length=120)
    logo = models.ImageField(upload_to="partners/", blank=True)
    link = models.URLField(blank=True)
    description = models.CharField(max_length=200, blank=True)
    order = models.PositiveSmallIntegerField(default=0, help_text="Lower numbers come first.")

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.name


class GalleryPhoto(Content):
    photo = models.ImageField(upload_to="gallery/")
    caption = models.CharField(max_length=160)
    date = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ["-date", "-id"]

    def __str__(self):
        return self.caption


class Page(SlugMixin, Content):
    title = models.CharField(max_length=100)
    body = models.TextField("Text")
    in_footer = models.BooleanField("Link in the footer", default=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("page", args=[self.slug])


class LabTheme(Content):
    title = models.CharField(max_length=100)
    question = models.CharField("Research question", max_length=200)
    text = models.TextField(max_length=600)
    icon = models.CharField(max_length=20, choices=Icon, default=Icon.RESEARCH)
    order = models.PositiveSmallIntegerField(default=0, help_text="Lower numbers come first.")

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class Opening(SlugMixin, Content):
    class Kind(models.TextChoices):
        INTERNSHIP = "internship", "Internship"
        LAB = "lab", "Research lab"
        VOLUNTEER = "volunteer", "Volunteering"
        JOB = "job", "Job"

    title = models.CharField(max_length=120)
    kind = models.CharField("Type", max_length=12, choices=Kind, default=Kind.INTERNSHIP)
    summary = models.TextField(max_length=300)
    body = models.TextField("Full description")
    location = models.CharField(max_length=100, blank=True)
    commitment = models.CharField("Duration or hours", max_length=100, blank=True)
    support = models.CharField("Pay or support", max_length=160, blank=True)
    deadline = models.DateField(null=True, blank=True, help_text="Leave empty to stay open.")

    class Meta:
        ordering = ["deadline", "id"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("opening", args=[self.slug])

    @property
    def is_open(self):
        return self.is_published and (not self.deadline or self.deadline >= timezone.localdate())


def application_reference():
    alphabet = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"
    return "NC-" + "".join(secrets.choice(alphabet) for _ in range(7))


class Application(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "New"
        REVIEWING = "reviewing", "Reviewing"
        SHORTLISTED = "shortlisted", "Shortlisted"
        ACCEPTED = "accepted", "Accepted"
        DECLINED = "declined", "Declined"

    reference = models.CharField(max_length=12, unique=True, default=application_reference, editable=False)
    opening = models.ForeignKey(Opening, on_delete=models.PROTECT, related_name="applications")
    name = models.CharField("Full name", max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    address = models.CharField("District or city", max_length=100)
    institution = models.CharField("College, university or employer", max_length=140)
    field_of_study = models.CharField("Field of study or work", max_length=140)
    level = models.CharField("Current level", max_length=60)
    theme = models.ForeignKey(
        LabTheme, null=True, blank=True, on_delete=models.SET_NULL, verbose_name="Research theme"
    )
    skills = models.TextField(max_length=1000)
    motivation = models.TextField("Why do you want to join?", max_length=2500)
    availability = models.CharField(max_length=160)
    link = models.URLField("LinkedIn, GitHub or portfolio", blank=True)
    cv = models.FileField("CV", upload_to="cv/%Y/", storage=private_storage)
    consent = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(max_length=12, choices=Status, default=Status.NEW)
    notes = models.TextField("Private notes", blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.reference})"


class Message(models.Model):
    name = models.CharField("Your name", max_length=100)
    email = models.EmailField("Your email")
    phone = models.CharField("Phone (optional)", max_length=30, blank=True)
    subject = models.CharField(max_length=140)
    body = models.TextField("Message", max_length=4000)
    created_at = models.DateTimeField(auto_now_add=True)
    is_done = models.BooleanField("Dealt with", default=False)

    class Meta:
        ordering = ["is_done", "-created_at"]

    def __str__(self):
        return self.subject


MONTHS = [(n, calendar.month_name[n]) for n in range(1, 13)]


class CropWindow(Content):
    class Zone(models.TextChoices):
        TERAI = "terai", "Terai and inner Terai"
        MIDHILL = "midhill", "Mid-hills"
        HIGHHILL = "highhill", "High hills"

    class Kind(models.TextChoices):
        CEREAL = "cereal", "Cereals"
        PULSE = "pulse", "Pulses and oilseeds"
        VEGETABLE = "vegetable", "Vegetables"
        FRUIT = "fruit", "Fruit and cash crops"

    crop = models.CharField(max_length=60)
    crop_nepali = models.CharField(max_length=60, blank=True)
    kind = models.CharField("Type", max_length=10, choices=Kind, default=Kind.VEGETABLE)
    zone = models.CharField(max_length=10, choices=Zone)
    sow_from = models.PositiveSmallIntegerField(choices=MONTHS)
    sow_to = models.PositiveSmallIntegerField(choices=MONTHS)
    harvest_from = models.PositiveSmallIntegerField(choices=MONTHS, null=True, blank=True)
    harvest_to = models.PositiveSmallIntegerField(choices=MONTHS, null=True, blank=True)
    note = models.CharField(max_length=200, blank=True)
    source_name = models.CharField("Source", max_length=140)
    source_link = models.URLField(max_length=300, blank=True)

    class Meta:
        ordering = ["kind", "crop"]
        verbose_name = "crop calendar entry"
        verbose_name_plural = "crop calendar entries"

    def __str__(self):
        return f"{self.crop}, {self.get_zone_display()}"


class ToolUse(models.Model):
    """Daily counts only. No visitor details are kept."""

    tool = models.CharField(max_length=30)
    date = models.DateField(default=timezone.localdate)
    count = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["tool", "date"], name="one_count_per_day")]


class Activity(models.Model):
    user = models.CharField(max_length=150)
    action = models.CharField(max_length=250)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
