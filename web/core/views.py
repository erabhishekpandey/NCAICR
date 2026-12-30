"""Public pages."""
import mimetypes

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import SuspiciousFileOperation
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils._os import safe_join
from django.views.decorators.http import require_GET

from . import agri, charts
from .first_content import STATIC_PRIVACY
from .forms import ApplicationForm, MessageForm
from .models import (
    CropWindow, Event, FocusArea, GalleryPhoto, LabTheme, Opening, Page, Partner, Post, Project,
    Resource, TeamMember,
)
from .services import notify_office, too_many

TOOLS = [
    {"url": "crop_calendar", "icon": "calendar", "name": "Crop calendar", "action": "See what to plant",
     "text": "Sowing and harvest months for 17 crops in the Terai, mid-hills and high hills, with sources."},
    {"url": "climate", "icon": "rain", "name": "Rain and climate risk", "action": "Check your area",
     "text": "A 14-day outlook with flood, heat, cold and dry-spell warnings, beside normal monthly rainfall."},
    {"url": "advisor", "icon": "chat", "name": "AI agriculture consultant", "action": "Ask a question",
     "text": "Ask about your crop, soil or water in Nepali or English."},
    {"url": "irrigation", "icon": "water", "name": "Irrigation planner", "action": "Plan your water",
     "text": "How much water your crop needs this month, and how long to run the pump."},
    {"url": "fertiliser", "icon": "bag", "name": "Fertiliser calculator", "action": "Work out the bags",
     "text": "Turn a nutrient dose into kilos of urea, DAP and potash for your ropani, kattha or bigha."},
    {"url": "solar", "icon": "solar", "name": "Solar pump sizing", "action": "Size a pump",
     "text": "Estimate the solar panel size for the water you need and the height you lift it."},
]


def farming_zones():
    texts = {"terai": "Flat, warm plains in the south. Rice, wheat, mustard and vegetables.",
             "midhill": "Terraced slopes. Maize, rice, potato and vegetables.",
             "highhill": "Short, cool seasons. Potato and hardy vegetables."}
    return [{"key": key, "name": label, "text": texts[key]} for key, label in CropWindow.Zone.choices]


def visible(request, model):
    """Staff can open drafts by their address. Visitors see published items only."""
    return model.objects.all() if request.user.is_staff else model.objects.public()


def normal_rain_chart(place, highlight=None):
    rows = [(m, v, f"{m}: {v:.0f} mm") for m, v in zip(agri.MONTHS, place["rain"])]
    return charts.bars(rows, "mm", f"Normal monthly rainfall at {place['name']}", highlight=highlight)


def tools_for_page():
    """The cards of the tools. The GitHub Pages copy has no server for the AI consultant."""
    if not settings.STATIC_SITE:
        return TOOLS
    later = {"text": "Opens soon. It will answer questions about your crop, soil or water in Nepali or English.",
             "action": "What to use until then"}
    return [t | later if t["url"] == "advisor" else t for t in TOOLS]


def page_size(normal):
    return 1000 if settings.STATIC_SITE else normal


def application_email(item):
    """The questions of the application form, for the GitHub Pages copy."""
    lines = ["Name:", "Phone:", "Address:", "College or workplace:", "Field of study:", "Current level:",
             *(["Lab theme:"] if item.kind == "lab" else []), "Skills:", "Why I want to join:",
             "When I can start and hours a week:", "",
             "My CV is attached. NCAICR may keep these details to assess my application and contact me about it."]
    return "\n".join(lines)


def home(request):
    month = timezone.localdate().month
    place = agri.get_place("itahari")
    return render(request, "public/home.html", {
        "tools": tools_for_page(), "place": place,
        "tool_data": agri.browser_data("places") if settings.STATIC_SITE else None, "month_name": f"{timezone.localdate():%B}",
        "rain_now": place["rain"][month - 1], "chart": normal_rain_chart(place, month - 1),
        "zones": farming_zones(), "focus": FocusArea.objects.public(),
        "projects": Project.objects.public()[:3],
        "posts": Post.objects.public()[:3],
        "events": Event.objects.public().filter(starts_at__gte=timezone.now()).order_by("starts_at")[:2],
        "openings": [o for o in Opening.objects.public() if o.is_open][:3],
        "partners": Partner.objects.public(),
    })


def about(request):
    return render(request, "public/about.html", {
        "focus": FocusArea.objects.public(), "partners": Partner.objects.public(),
    })


def team(request):
    members = TeamMember.objects.public()
    groups = [(g.label, [m for m in members if m.group == g.value]) for g in TeamMember.Group]
    return render(request, "public/team.html", {"groups": [g for g in groups if g[1]]})


def projects(request):
    status = request.GET.get("status", "")
    rows = Project.objects.public()
    statuses = [(v, label) for v, label in Project.Status.choices if rows.filter(status=v).exists()]
    if status in Project.Status.values:
        rows = rows.filter(status=status)
    return render(request, "public/projects.html", {"projects": rows, "status": status, "statuses": statuses})


def project(request, slug):
    return render(request, "public/project.html", {"item": get_object_or_404(visible(request, Project), slug=slug)})


def news(request):
    rows = Post.objects.public()
    query = request.GET.get("q", "").strip()[:80]
    if query:
        rows = rows.filter(Q(title__icontains=query) | Q(body__icontains=query))
    page = Paginator(rows, page_size(9)).get_page(request.GET.get("page"))
    return render(request, "public/news.html", {"page": page, "query": query})


def post(request, slug):
    item = get_object_or_404(visible(request, Post), slug=slug)
    return render(request, "public/post.html", {
        "item": item, "more": Post.objects.public().exclude(pk=item.pk)[:3],
    })


def events(request):
    now = timezone.now()
    rows = Event.objects.public()
    return render(request, "public/events.html", {
        "upcoming": rows.filter(starts_at__gte=now).order_by("starts_at"),
        "past": rows.filter(starts_at__lt=now)[:20],
    })


def resources(request):
    return render(request, "public/resources.html", {"resources": Resource.objects.public()})


def gallery(request):
    page = Paginator(GalleryPhoto.objects.public(), page_size(24)).get_page(request.GET.get("page"))
    return render(request, "public/gallery.html", {"page": page})


def page(request, slug):
    item = get_object_or_404(visible(request, Page), slug=slug)
    if settings.STATIC_SITE and slug == "privacy":
        item.body = STATIC_PRIVACY
    return render(request, "public/page.html", {"item": item})


def lab(request):
    return render(request, "public/lab.html", {
        "themes": LabTheme.objects.public(),
        "people": TeamMember.objects.public().filter(group="lab"),
        "openings": [o for o in Opening.objects.public().filter(kind="lab") if o.is_open],
    })


def opportunities(request):
    rows = [o for o in Opening.objects.public() if o.is_open]
    return render(request, "public/opportunities.html", {"openings": rows})


def opening(request, slug):
    item = get_object_or_404(visible(request, Opening), slug=slug)
    form = ApplicationForm(opening=item)
    if request.method == "POST":
        if not item.is_open:
            messages.error(request, "Applications for this opening have closed.")
            return redirect(item)
        form = ApplicationForm(request.POST, request.FILES, opening=item)
        if too_many(request, "apply", 10, 3600):
            form.add_error(None, "Too many tries from your connection. Please wait an hour.")
        elif form.is_valid():
            saved = form.save()
            notify_office(
                f"New application: {item.title}",
                f"{saved.name} applied for {item.title}.\nReference: {saved.reference}\n\n"
                f"Read it here: {request.build_absolute_uri(reverse('panel_application', args=[saved.pk]))}",
            )
            request.session["applied"] = saved.reference
            return redirect("applied")
    return render(request, "public/opening.html", {
        "item": item, "form": form, "themes": LabTheme.objects.public(), "mail_body": application_email(item),
    })


def applied(request):
    reference = request.session.get("applied")
    if not reference:
        return redirect("opportunities")
    return render(request, "public/applied.html", {"reference": reference})


def contact(request):
    form = MessageForm(initial={"subject": request.GET.get("subject", "")[:140]})
    if request.method == "POST":
        form = MessageForm(request.POST)
        if too_many(request, "contact", 6, 3600):
            form.add_error(None, "Too many messages from your connection. Please wait an hour, or email us.")
        elif form.is_valid():
            saved = form.save()
            notify_office(f"Website message: {saved.subject}",
                          f"From {saved.name} <{saved.email}> {saved.phone}\n\n{saved.body}")
            messages.success(request, "Thank you. Your message has reached our office.")
            return redirect("contact")
    return render(request, "public/contact.html", {"form": form})


@require_GET
def media(request, path):
    """Uploaded photos and PDFs. Large sites should let the web server do this."""
    try:
        full = safe_join(settings.MEDIA_ROOT, path)
        handle = open(full, "rb")
    except (SuspiciousFileOperation, ValueError, OSError) as exc:
        raise Http404 from exc
    kind = mimetypes.guess_type(path)[0]
    response = FileResponse(handle, content_type=kind or "application/octet-stream")
    response["Cache-Control"] = "public, max-age=604800"
    response["X-Content-Type-Options"] = "nosniff"
    return response


@require_GET
def robots(request):
    return HttpResponse(
        f"User-agent: *\nDisallow: /panel/\nSitemap: {request.build_absolute_uri('/sitemap.xml')}\n",
        content_type="text/plain",
    )


@require_GET
def sitemap(request):
    names = ["home", "about", "team", "projects", "news", "events", "resources", "lab",
             "opportunities", "contact", "tools"] + [t["url"] for t in TOOLS]
    paths = [reverse(n) for n in names]
    for model in (Project, Post, Page, Opening):
        paths += [o.get_absolute_url() for o in model.objects.public()]
    urls = [request.build_absolute_uri(p) for p in paths]
    return render(request, "public/sitemap.xml", {"urls": urls}, content_type="application/xml")


# Addresses of the first website, so that shared links keep working.
OLD_PAGES = {
    "index": "home", "about": "about", "journey": "about", "approach": "about", "themes": "about",
    "impact": "about", "collaborators": "about", "awards": "about", "team": "team",
    "programs": "projects", "projects": "projects", "innovations": "projects", "academy": "opportunities",
    "engage": "opportunities", "get-involved": "opportunities", "labs": "lab", "research": "lab",
    "events": "events", "publications": "resources", "news": "news", "blog": "news",
    "videos": "gallery", "gallery": "gallery", "contact": "contact", "whistleblowing": "contact",
}


def old_page(request, name):
    if name not in OLD_PAGES:
        raise Http404
    return redirect(OLD_PAGES[name], permanent=True)


def not_found(request, exception):
    return render(request, "public/404.html", status=404)
