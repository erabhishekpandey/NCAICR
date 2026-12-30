"""The staff panel at /panel/. SECTIONS lists what staff can manage; the same
list, edit and delete views serve every section."""
import csv
from functools import wraps

from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView, redirect_to_login
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, ProtectedError, Q, Sum
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import models as m
from .forms import QuickPostForm, ReviewForm, SettingsForm, StaffForm, panel_form
from .services import record, too_many

SECTIONS = {
    "posts": {
        "model": m.Post, "title": "News and posts", "one": "post", "search": "title",
        "fields": ["title", "kind", "body", "photo", "picture", "date", "author", "is_published"],
        "columns": [("kind", "Type"), ("date", "Date")],
    },
    "projects": {
        "model": m.Project, "title": "Projects", "one": "project", "search": "title",
        "fields": ["title", "status", "summary", "body", "photo", "picture", "location", "partners", "start_date",
                   "end_date", "order", "is_published"],
        "columns": [("status", "Status"), ("location", "Location")],
    },
    "team": {
        "model": m.TeamMember, "title": "Team members", "one": "team member", "search": "name",
        "fields": ["name", "role", "group", "photo", "bio", "link", "order", "is_published"],
        "columns": [("role", "Role"), ("group", "Group")],
    },
    "events": {
        "model": m.Event, "title": "Events", "one": "event", "search": "title",
        "fields": ["title", "starts_at", "ends_at", "location", "body", "photo", "signup_link", "is_published"],
        "columns": [("starts_at", "Starts"), ("location", "Location")],
    },
    "openings": {
        "model": m.Opening, "title": "Internships and roles", "one": "opening", "search": "title",
        "fields": ["title", "kind", "summary", "body", "location", "commitment", "support", "deadline",
                   "is_published"],
        "columns": [("kind", "Type"), ("deadline", "Deadline")],
    },
    "lab-themes": {
        "model": m.LabTheme, "title": "Research lab themes", "one": "lab theme", "search": "title",
        "fields": ["title", "question", "text", "icon", "order", "is_published"],
        "columns": [("question", "Question")],
    },
    "resources": {
        "model": m.Resource, "title": "Resources and publications", "one": "resource", "search": "title",
        "fields": ["title", "summary", "file", "link", "date", "is_published"],
        "columns": [("date", "Date")],
    },
    "gallery": {
        "model": m.GalleryPhoto, "title": "Photo gallery", "one": "photo", "search": "caption",
        "fields": ["photo", "caption", "date", "is_published"],
        "columns": [("date", "Date")],
    },
    "partners": {
        "model": m.Partner, "title": "Partners", "one": "partner", "search": "name",
        "fields": ["name", "logo", "link", "description", "order", "is_published"],
        "columns": [("description", "Description")],
    },
    "focus-areas": {
        "model": m.FocusArea, "title": "Focus areas", "one": "focus area", "search": "title",
        "fields": ["title", "text", "icon", "order", "is_published"], "columns": [],
    },
    "pages": {
        "model": m.Page, "title": "Other pages", "one": "page", "search": "title",
        "fields": ["title", "body", "in_footer", "is_published"], "columns": [],
    },
    "crop-calendar": {
        "model": m.CropWindow, "title": "Crop calendar", "one": "crop calendar entry", "search": "crop",
        "fields": ["crop", "crop_nepali", "kind", "zone", "sow_from", "sow_to", "harvest_from", "harvest_to",
                   "note", "source_name", "source_link", "is_published"],
        "columns": [("zone", "Zone"), ("source_name", "Source")],
    },
}
MENU = [(key, s["title"]) for key, s in SECTIONS.items()]


def staff(view=None, *, owner=False, permission=None):
    """Require a staff login, and optionally an owner or one permission."""
    def wrap(func):
        @wraps(func)
        def inner(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if not request.user.is_staff or (owner and not request.user.is_superuser) or (
                permission and not request.user.has_perm(permission)
            ):
                raise PermissionDenied
            response = func(request, *args, **kwargs)
            response["Cache-Control"] = "no-store"
            return response
        return inner
    return wrap(view) if view else wrap


reviewer = staff(permission="core.view_application")


def page(request, template, **context):
    return render(request, f"panel/{template}.html", {"menu": MENU, **context})


class Login(LoginView):
    template_name = "panel/login.html"
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        del context["site"]  # Django's own "site" would hide our website settings
        return context

    def post(self, request, *args, **kwargs):
        if too_many(request, "login", 10, 900):
            messages.error(request, "Too many tries. Please wait 15 minutes.")
            return redirect("panel_login")
        return super().post(request, *args, **kwargs)


@staff
def home(request):
    form = QuickPostForm()
    if request.method == "POST":
        form = QuickPostForm(request.POST, request.FILES)
        if form.is_valid():
            form.instance.author = request.user.get_full_name()
            form.instance.is_published = "draft" not in request.POST
            item = form.save()
            record(request.user, f"{'Published' if item.is_published else 'Drafted'} the post “{item.title}”")
            messages.success(request, "Your post is live." if item.is_published else "Your draft is saved.")
            return redirect("panel_home")
    since = timezone.localdate() - timezone.timedelta(days=30)
    return page(
        request, "home", form=form, posts=m.Post.objects.all()[:6], activity=m.Activity.objects.all()[:8],
        counts=[("Projects", m.Project.objects.count(), "projects"), ("Team members", m.TeamMember.objects.count(), "team"),
                ("Posts", m.Post.objects.count(), "posts")],
        tool_use=m.ToolUse.objects.filter(date__gte=since).values("tool").annotate(total=Sum("count")).order_by("-total"),
    )


def section_or_404(key):
    if key not in SECTIONS:
        raise Http404
    return {"key": key, **SECTIONS[key]}


@staff
def item_list(request, key):
    section = section_or_404(key)
    query = request.GET.get("q", "").strip()[:80]
    rows = section["model"].objects.all()
    if query:
        rows = rows.filter(**{f"{section['search']}__icontains": query})
    return page(request, "list", section=section, query=query,
                rows=Paginator(rows, 30).get_page(request.GET.get("page")))


@staff
def item_edit(request, key, pk=None):
    section = section_or_404(key)
    item = get_object_or_404(section["model"], pk=pk) if pk else None
    form = panel_form(section["model"], section["fields"])(
        request.POST or None, request.FILES or None, instance=item
    )
    if request.method == "POST" and form.is_valid():
        saved = form.save()
        record(request.user, f"{'Edited' if pk else 'Added'} the {section['one']} “{saved}”")
        messages.success(request, f"Saved “{saved}”.")
        return redirect("panel_list", key=key)
    link = item.get_absolute_url() if item and hasattr(item, "get_absolute_url") else None
    return page(request, "edit", section=section, form=form, item=item, link=link)


@staff
@require_POST
def item_toggle(request, key, pk):
    section = section_or_404(key)
    item = get_object_or_404(section["model"], pk=pk)
    item.is_published = not item.is_published
    item.save(update_fields=["is_published", "updated_at"])
    record(request.user, f"{'Showed' if item.is_published else 'Hid'} the {section['one']} “{item}”")
    messages.success(request, f"“{item}” is now {'on the website' if item.is_published else 'hidden'}.")
    return redirect("panel_list", key=key)


@staff
def item_delete(request, key, pk):
    section = section_or_404(key)
    item = get_object_or_404(section["model"], pk=pk)
    if request.method == "POST":
        name = str(item)
        try:
            item.delete()
        except ProtectedError:
            messages.error(request, "This opening has applications, so it can't be deleted. Hide it instead.")
        else:
            record(request.user, f"Deleted the {section['one']} “{name}”")
            messages.success(request, f"Deleted “{name}”.")
        return redirect("panel_list", key=key)
    return page(request, "delete", section=section, item=item)


@reviewer
def applications(request):
    rows = m.Application.objects.select_related("opening", "theme")
    query, status, opening = (request.GET.get(k, "").strip()[:80] for k in ("q", "status", "opening"))
    if query:
        rows = rows.filter(Q(name__icontains=query) | Q(email__icontains=query) | Q(reference__iexact=query))
    if status in m.Application.Status.values:
        rows = rows.filter(status=status)
    if opening.isdigit():
        rows = rows.filter(opening_id=opening)
    if request.GET.get("export") == "csv":
        record(request.user, f"Downloaded {rows.count()} applications as a spreadsheet")
        return applications_csv(rows)
    return page(
        request, "applications", rows=Paginator(rows, 30).get_page(request.GET.get("page")), query=query,
        status=status, opening=opening, statuses=m.Application.Status.choices,
        openings=m.Opening.objects.annotate(n=Count("applications")).filter(n__gt=0),
    )


def safe_cell(value):
    """Stop spreadsheets from running a cell that an applicant typed as a formula."""
    text = str(value if value is not None else "")
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def applications_csv(rows):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="applications.csv"'
    response.write("\ufeff")  # so that Excel reads Nepali text correctly
    out = csv.writer(response)
    columns = ["reference", "created_at", "status", "opening", "theme", "name", "email", "phone", "address",
               "institution", "field_of_study", "level", "skills", "motivation", "availability", "link", "notes"]
    out.writerow(columns)
    for row in rows:
        out.writerow([safe_cell(getattr(row, c)) for c in columns])
    return response


@reviewer
def application(request, pk):
    item = get_object_or_404(m.Application, pk=pk)
    form = ReviewForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        record(request.user, f"Marked application {item.reference} as {item.get_status_display().lower()}")
        messages.success(request, "Saved.")
        return redirect("panel_application", pk=pk)
    return page(request, "application", item=item, form=form)


@reviewer
@require_POST
def application_delete(request, pk):
    item = get_object_or_404(m.Application, pk=pk)
    reference = item.reference
    item.cv.delete(save=False)
    item.delete()
    record(request.user, f"Deleted application {reference} and its CV")
    messages.success(request, "The application and CV are deleted.")
    return redirect("panel_applications")


@reviewer
def application_cv(request, pk):
    item = get_object_or_404(m.Application, pk=pk)
    extension = item.cv.name.rsplit(".", 1)[-1]
    try:
        handle = item.cv.open("rb")
    except FileNotFoundError as exc:
        raise Http404 from exc
    return FileResponse(handle, as_attachment=True, filename=f"{item.reference}.{extension}")


@staff
def inbox(request):
    if request.method == "POST":
        item = get_object_or_404(m.Message, pk=request.POST.get("id"))
        if request.POST.get("action") == "delete":
            item.delete()
            record(request.user, "Deleted a website message")
        else:
            item.is_done = not item.is_done
            item.save(update_fields=["is_done"])
        return redirect("panel_inbox")
    return page(request, "inbox", rows=Paginator(m.Message.objects.all(), 20).get_page(request.GET.get("page")))


@staff(owner=True)
def site_settings(request):
    form = SettingsForm(request.POST or None, instance=m.SiteSettings.objects.first())
    if request.method == "POST" and form.is_valid():
        form.save()
        record(request.user, "Changed the website settings")
        messages.success(request, "The website settings are saved.")
        return redirect("panel_settings")
    return page(request, "settings", form=form)


@staff(owner=True)
def people(request):
    return page(request, "people", people=User.objects.filter(is_staff=True).order_by("-is_superuser", "username"))


@staff(owner=True)
def person(request, pk=None):
    item = get_object_or_404(User, pk=pk, is_staff=True) if pk else None
    form = StaffForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        if user == request.user:
            update_session_auth_hash(request, user)
        record(request.user, f"{'Edited' if pk else 'Added'} the staff login “{user.username}”")
        messages.success(request, f"Saved the login for {user.username}.")
        return redirect("panel_people")
    return page(request, "person", form=form, item=item)


@staff
def password(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        update_session_auth_hash(request, form.save())
        messages.success(request, "Your password is changed.")
        return redirect("panel_home")
    return page(request, "password", form=form)
