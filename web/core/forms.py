import time

from django import forms
from django.contrib.auth.models import Permission, User
from django.contrib.auth.password_validation import validate_password
from django.core import signing
from django.db import models

from . import agri
from .models import Application, LabTheme, Message, Post, SiteSettings
from .services import shrink_photo

MB = 1024 * 1024


def check_file(upload, kinds, limit_mb):
    """Check the size, the extension and the first bytes of an upload."""
    if upload.size > limit_mb * MB:
        raise forms.ValidationError(f"The file is larger than {limit_mb} MB.")
    signatures = {"pdf": b"%PDF-", "docx": b"PK\x03\x04"}
    extension = upload.name.rsplit(".", 1)[-1].lower()
    head = upload.read(5)
    upload.seek(0)
    if extension not in kinds or not head.startswith(signatures[extension]):
        raise forms.ValidationError("Upload a " + " or ".join(k.upper() for k in kinds) + " file.")
    return upload


class UploadInput(forms.ClearableFileInput):
    """A plain file input. The page template shows the current file and a remove box."""

    template_name = "django/forms/widgets/file.html"


class PhotoField(forms.ImageField):
    widget = UploadInput

    def clean(self, data, initial=None):
        if data and getattr(data, "size", 0) > 12 * MB:
            raise forms.ValidationError("The photo is larger than 12 MB.")
        cleaned = super().clean(data, initial)
        if cleaned and cleaned is not initial and data:
            cleaned.seek(0)
            try:
                return shrink_photo(cleaned)
            except Exception as exc:
                raise forms.ValidationError("This photo could not be read. Try a JPG or PNG.") from exc
        return cleaned


class PublicForm(forms.ModelForm):
    """Adds two quiet spam checks: a hidden field and a minimum fill time."""

    website = forms.CharField(required=False)
    stamp = forms.CharField(required=False, widget=forms.HiddenInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["website"].widget.attrs.update(tabindex="-1", autocomplete="off")
        self.fields["stamp"].initial = signing.dumps(int(time.time()), salt="form")
        for name, hint in {"name": "name", "email": "email", "phone": "tel"}.items():
            if name in self.fields:
                self.fields[name].widget.attrs["autocomplete"] = hint

    def clean(self):
        data = super().clean()
        try:
            started = signing.loads(data.get("stamp") or "", salt="form", max_age=24 * 3600)
        except signing.BadSignature:
            raise forms.ValidationError("This form expired. Please send it again.") from None
        if data.get("website") or time.time() - started < 2:
            raise forms.ValidationError("Your form could not be sent. Please try again.")
        return data

    def visible_main(self):
        return [f for f in self.visible_fields() if f.name not in ("website", "consent")]


class MessageForm(PublicForm):
    class Meta:
        model = Message
        fields = ["name", "email", "phone", "subject", "body"]
        widgets = {"body": forms.Textarea(attrs={"rows": 7})}


LEVELS = ["School (+2 or below)", "Bachelor's student", "Bachelor's degree", "Master's student",
          "Master's degree", "PhD student or PhD", "Working professional", "Other"]


class ApplicationForm(PublicForm):
    level = forms.ChoiceField(label="Current level", choices=[(v, v) for v in LEVELS])

    class Meta:
        model = Application
        fields = ["name", "email", "phone", "address", "institution", "field_of_study", "level",
                  "theme", "skills", "motivation", "availability", "link", "cv", "consent"]
        widgets = {"skills": forms.Textarea(attrs={"rows": 4}),
                   "motivation": forms.Textarea(attrs={"rows": 7})}
        help_texts = {
            "skills": "For example field work, lab methods, Python, GIS, AutoCAD, writing or languages.",
            "motivation": "Tell us what you want to learn or contribute. A few honest paragraphs are enough.",
            "availability": "When you can start and how many hours a week you have.",
            "cv": "PDF or Word (.docx), up to 5 MB.",
        }

    def __init__(self, *args, opening, **kwargs):
        super().__init__(*args, **kwargs)
        self.opening = opening
        if opening.kind == "lab":
            self.fields["theme"].queryset = LabTheme.objects.public()
            self.fields["theme"].required = True
        else:
            del self.fields["theme"]
        self.fields["cv"].widget = forms.FileInput(attrs={"accept": ".pdf,.docx"})
        self.fields["consent"].required = True
        self.fields["consent"].label = (
            "NCAICR may keep these details to assess my application and contact me about it."
        )

    def clean_cv(self):
        return check_file(self.cleaned_data["cv"], ("pdf", "docx"), 5)

    def save(self, commit=True):
        self.instance.opening = self.opening
        return super().save(commit)


# ---------------------------------------------------------------- tools

def options(mapping):
    return [(key, value[0] if isinstance(value, tuple) else value) for key, value in mapping.items()]


class PlaceForm(forms.Form):
    place = forms.ChoiceField(label="Weather station")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        groups = {}
        for p in agri.places():
            groups.setdefault(f"{p['province']} Province", []).append((p["key"], p["name"]))
        self.fields["place"].choices = list(groups.items())


class FertiliserForm(forms.Form):
    crop = forms.ChoiceField(choices=[*options(agri.DOSES), ("custom", "Another crop or my soil test")])
    area = forms.FloatField(label="Land area", min_value=0.01, max_value=100000)
    unit = forms.ChoiceField(choices=options(agri.LAND_UNITS))
    n = forms.FloatField(label="Nitrogen, N (kg/ha)", min_value=0, max_value=500, required=False)
    p = forms.FloatField(label="Phosphorus, P₂O₅ (kg/ha)", min_value=0, max_value=500, required=False)
    k = forms.FloatField(label="Potash, K₂O (kg/ha)", min_value=0, max_value=500, required=False)

    def clean(self):
        data = super().clean()
        crop = data.get("crop")
        if crop in agri.DOSES:
            data["n"], data["p"], data["k"] = agri.DOSES[crop][1:4]
        elif crop == "custom" and not any(data.get(x) for x in "npk"):
            raise forms.ValidationError("Enter the nitrogen, phosphorus and potash dose from your soil test.")
        for x in "npk":
            data[x] = data.get(x) or 0
        return data


class IrrigationForm(PlaceForm):
    month = forms.TypedChoiceField(coerce=int, choices=list(enumerate(agri.MONTHS, 1)))
    crop = forms.ChoiceField(choices=options(agri.KC))
    stage = forms.ChoiceField(label="Crop stage", choices=options(agri.STAGES))
    area = forms.FloatField(label="Land area", min_value=0.01, max_value=100000)
    unit = forms.ChoiceField(choices=options(agri.LAND_UNITS))
    method = forms.ChoiceField(label="Irrigation method", choices=options(agri.METHODS))
    flow = forms.FloatField(
        label="Pump flow, litres a minute (optional)", min_value=1, max_value=20000, required=False,
        help_text="Time how long your pump takes to fill a bucket or drum.",
    )
    percolation = forms.FloatField(
        label="Rice only: water lost into the soil, mm a day", min_value=0, max_value=20,
        initial=5, required=False, help_text="Lower for clay soil, higher for sandy soil.",
    )


class SolarForm(forms.Form):
    litres = forms.FloatField(label="Water needed, litres a day", min_value=100, max_value=5_000_000)
    head = forms.FloatField(
        label="Total lift, metres", min_value=1, max_value=300,
        help_text="From the water level to the outlet, plus an allowance for pipe friction.",
    )
    sun = forms.FloatField(
        label="Peak sun hours a day", min_value=1, max_value=8, initial=4.5,
        help_text="Use the value for your site in the month you irrigate most.",
    )
    pump_eff = forms.FloatField(label="Pump and motor efficiency, %", min_value=10, max_value=90, initial=40)


# ---------------------------------------------------------------- panel

def panel_field(db_field, **kwargs):
    if isinstance(db_field, models.ImageField):
        return db_field.formfield(form_class=PhotoField, **kwargs)
    if isinstance(db_field, models.DateTimeField):
        field = db_field.formfield(**kwargs)
        field.widget = forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M")
        return field
    if isinstance(db_field, models.DateField):
        field = db_field.formfield(**kwargs)
        field.widget = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
        return field
    if isinstance(db_field, models.FileField):
        return db_field.formfield(widget=UploadInput(attrs={"accept": ".pdf"}), **kwargs)
    field = db_field.formfield(**kwargs)
    if isinstance(db_field, models.TextField):
        field.widget.attrs["rows"] = 14 if db_field.name in ("body", "about") else 4
        if db_field.name in ("body", "about"):
            field.widget.attrs["data-editor"] = "1"
    return field


class PanelForm(forms.ModelForm):
    def clean_file(self):
        upload = self.cleaned_data.get("file")
        return check_file(upload, ("pdf",), 20) if upload and "file" in self.files else upload

    def clean(self):
        data = super().clean()
        for start, end in (("start_date", "end_date"), ("starts_at", "ends_at")):
            if data.get(start) and data.get(end) and data[end] < data[start]:
                self.add_error(end, "The end is before the start.")
        if "file" in self.fields and not data.get("file") and not data.get("link"):
            self.add_error("file", "Add a PDF or a link.")
        if "harvest_from" in self.fields and bool(data.get("harvest_from")) != bool(data.get("harvest_to")):
            self.add_error("harvest_to", "Fill in both harvest months, or neither.")
        return data


def panel_form(model, fields):
    return forms.modelform_factory(model, form=PanelForm, fields=fields, formfield_callback=panel_field)


class QuickPostForm(forms.ModelForm):
    photo = PhotoField(required=False)

    class Meta:
        model = Post
        fields = ["title", "body", "photo"]


SettingsForm = forms.modelform_factory(
    SiteSettings, form=forms.ModelForm, fields="__all__", formfield_callback=panel_field
)


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ["status", "notes"]


class StaffForm(forms.ModelForm):
    ROLES = [("editor", "Editor: adds and edits content"),
             ("owner", "Owner: also manages settings and staff logins")]
    role = forms.ChoiceField(choices=ROLES)
    applications = forms.BooleanField(
        label="Can read applications and CVs", required=False,
        help_text="Owners always can. These are private details, so tick it only for people who review applicants.",
    )
    password = forms.CharField(
        label="Password", required=False, widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        help_text="At least 10 characters. Leave empty to keep the current password.",
    )

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "is_active"]
        labels = {"is_active": "Can log in"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["role"].initial = "owner" if self.instance.is_superuser else "editor"
            self.fields["applications"].initial = self.instance.has_perm("core.view_application")
        else:
            self.fields["password"].required = True
            self.fields["password"].help_text = "At least 10 characters."

    def clean(self):
        data = super().clean()
        if data.get("password"):
            try:
                validate_password(data["password"], self.instance)
            except forms.ValidationError as exc:
                self.add_error("password", exc)
        loses_owner = data.get("role") != "owner" or not data.get("is_active")
        if self.instance.pk and User.objects.get(pk=self.instance.pk).is_superuser and loses_owner:
            others = User.objects.filter(is_superuser=True, is_active=True).exclude(pk=self.instance.pk)
            if not others.exists():
                raise forms.ValidationError("This is the only owner. Make someone else an owner first.")
        return data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = True
        user.is_superuser = self.cleaned_data["role"] == "owner"
        if self.cleaned_data["password"]:
            user.set_password(self.cleaned_data["password"])
        user.save()
        permission = Permission.objects.get(codename="view_application", content_type__app_label="core")
        if self.cleaned_data["applications"]:
            user.user_permissions.add(permission)
        else:
            user.user_permissions.remove(permission)
        return user
