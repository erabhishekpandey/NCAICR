"""The public tools."""
from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import advisor as consultant
from . import agri, charts
from .forms import FertiliserForm, IrrigationForm, PlaceForm, SolarForm
from .models import CropWindow
from .services import count_tool, too_many
from .views import normal_rain_chart, tools_for_page


def browser_data(*names, **extra):
    """Data for the GitHub Pages copy, where the browser does the calculations."""
    return {**agri.browser_data(*names), **extra} if settings.STATIC_SITE else None


def index(request):
    return render(request, "tools/index.html", {"tools": tools_for_page()})


def crop_calendar(request):
    zones = CropWindow.Zone
    zone = request.GET.get("zone")
    zone = zone if zone in zones.values else "terai"
    kind = request.GET.get("kind", "")
    try:
        month = int(request.GET.get("month", ""))
    except ValueError:
        month = 0
    month = month if 1 <= month <= 12 else 0
    now = timezone.localdate().month

    rows = CropWindow.objects.public().filter(zone=zone)
    if kind in CropWindow.Kind.values:
        rows = rows.filter(kind=kind)
    table = []
    for row in rows:
        sow = agri.months_between(row.sow_from, row.sow_to)
        harvest = agri.months_between(row.harvest_from, row.harvest_to)
        if month and month not in sow:
            continue
        cells = [{"name": agri.MONTHS[m - 1], "sow": m in sow, "harvest": m in harvest, "now": m == now}
                 for m in range(1, 13)]
        table.append({"row": row, "cells": cells})
    count_tool("crop calendar")
    return render(request, "tools/crop_calendar.html", {
        "table": table, "zones": zones.choices, "zone": zone, "zone_name": zones(zone).label,
        "kinds": CropWindow.Kind.choices, "kind": kind, "month": month,
        "months": list(enumerate(agri.MONTHS, 1)), "now": now,
        "tool_data": browser_data(crops=list(CropWindow.objects.public().values(
            "crop", "crop_nepali", "kind", "zone", "sow_from", "sow_to", "harvest_from", "harvest_to", "note",
            "source_name", "source_link"))),
        "sources": sorted({(t["row"].source_name, t["row"].source_link) for t in table}),
    })


def climate(request):
    place = agri.get_place(request.GET.get("place", "itahari"))
    days = None if settings.STATIC_SITE else agri.fetch_forecast(place)
    context = {
        "form": PlaceForm(initial={"place": place["key"]}), "place": place,
        "days": days, "chart": normal_rain_chart(place, timezone.localdate().month - 1),
        "normals": [{"month": m, "rain": r, "tmax": hi, "tmin": lo} for m, r, hi, lo in
                    zip(agri.MONTHS, place["rain"], place["tmax"], place["tmin"])],
        "tool_data": browser_data("places", "levels", "forecast_url", "forecast_fields"),
        "year_total": sum(place["rain"]), "agri": agri, "climate": agri.climate(),
        "monsoon_share": round(100 * sum(place["rain"][5:9]) / sum(place["rain"])),
    }
    if days:
        context["risks"] = agri.assess(days)
        context["forecast_total"] = sum(d["rain"] for d in days)
        rows = [(str(d["date"].day), d["rain"], f"{d['date']:%a} {d['date'].day} {d['date']:%b}: {d['rain']:.0f} mm")
                for d in days]
        context["forecast_chart"] = charts.bars(rows, "mm", f"Forecast daily rainfall at {place['name']}", height=210)
    count_tool("climate risk")
    return render(request, "tools/climate.html", context)


def fertiliser(request):
    form = FertiliserForm(request.GET or None, initial={"unit": "kattha", "area": 10})
    result = None
    if form.is_bound and form.is_valid():
        d = form.cleaned_data
        area = d["area"] * agri.LAND_UNITS[d["unit"]][1]
        result = agri.fertiliser(area, d["n"], d["p"], d["k"])
        result.update(area=area, n=d["n"], p=d["p"], k=d["k"], source=agri.DOSES.get(d["crop"]))
        result["conversions"] = [(name, area / size) for name, size in agri.LAND_UNITS.values()]
        count_tool("fertiliser")
    return render(request, "tools/fertiliser.html", {"form": form, "result": result, "doses": agri.DOSES,
                                                     "tool_data": browser_data("units", "doses")})


def irrigation(request):
    form = IrrigationForm(request.GET or None, initial={
        "place": "itahari", "month": timezone.localdate().month, "crop": "wheat", "stage": "mid",
        "area": 10, "unit": "kattha",
    })
    result = place = None
    if form.is_bound and form.is_valid():
        d = form.cleaned_data
        place = agri.get_place(d["place"])
        area = d["area"] * agri.LAND_UNITS[d["unit"]][1]
        result = agri.irrigation(place, d["month"], d["crop"], d["stage"], d["method"], area,
                                 d["flow"], d["percolation"] or 0)
        count_tool("irrigation")
    return render(request, "tools/irrigation.html", {
        "form": form, "result": result, "place": place,
        "tool_data": browser_data("places", "units", "kc", "methods", "days", "mid_month_day"),
    })


def solar(request):
    initial = {"litres": request.GET.get("litres", 20000)} if len(request.GET) == 1 else {"litres": 20000}
    form = SolarForm(request.GET if len(request.GET) > 1 else None, initial={**initial, "head": 15})
    result = None
    if form.is_bound and form.is_valid():
        d = form.cleaned_data
        result = agri.solar_pump(d["litres"], d["head"], d["sun"], d["pump_eff"] / 100)
        count_tool("solar pump")
    return render(request, "tools/solar.html", {"form": form, "result": result})


EXAMPLES = [
    "My wheat leaves are turning yellow from the tips. What should I check?",
    "धानको ब्याड कहिले राख्ने र बीउ कसरी उपचार गर्ने?",
    "How can I grow tomatoes in a plastic tunnel during the monsoon?",
]


def advisor(request):
    chat = request.session.get("chat", [])
    place = agri.get_place(request.session.get("chat_place", "itahari"))
    draft = ""
    if request.method == "POST" and consultant.is_enabled():
        draft = request.POST.get("question", "").strip()
        place = agri.get_place(request.POST.get("place", ""))
        error = None
        if not draft:
            error = "Type a question first."
        elif len(draft) > consultant.MAX_QUESTION:
            error = f"Please keep the question under {consultant.MAX_QUESTION} characters."
        elif too_many(request, "advisor", settings.ADVISOR_VISITOR_LIMIT, 24 * 3600):
            error = "You have reached today's limit of questions. Please come back tomorrow."
        elif not consultant.reserve_answer():
            error = "The consultant has reached today's limit. Please come back tomorrow, or send us a message."
        else:
            try:
                answer = consultant.ask(draft, chat, place)
            except consultant.AdvisorError as exc:
                error = str(exc)
            else:
                request.session["chat"] = [*chat, [draft, answer]][-consultant.MAX_TURNS:]
                request.session["chat_place"] = place["key"]
                return redirect("/tools/ai-consultant/#latest")
        messages.error(request, error)
    return render(request, "tools/advisor.html", {
        "enabled": consultant.is_enabled(), "chat": chat, "draft": draft, "examples": EXAMPLES,
        "form": PlaceForm(initial={"place": place["key"]}), "max_question": consultant.MAX_QUESTION,
    })


@require_POST
def advisor_clear(request):
    request.session.pop("chat", None)
    return redirect("advisor")
