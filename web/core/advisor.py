"""The AI consultant: one question and answer at a time through the Claude API."""
import logging

import anthropic
from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from . import agri
from .models import CropWindow, ToolUse

log = logging.getLogger(__name__)
COUNTER = "advisor-answers"
MAX_QUESTION = 1000
MAX_TURNS = 6  # question and answer pairs kept for follow-ups

RULES = """You are the agriculture consultant on the public website of NCAICR, the Nepal \
Centre for Agricultural Innovation and Climate Resilience, in Itahari, Sunsari. Farmers, \
students and extension workers in Nepal ask you about crops, soil, water, pests, farm \
machinery, renewable energy on farms, livestock basics, markets and climate adaptation.

How to answer:
- Reply in the language of the question. Many people write Nepali, sometimes in Roman letters.
- Lead with what to do. Use short sentences and plain words, with a short numbered list for \
steps. Stay under 250 words unless the person asks for detail.
- If the answer depends on something you were not told, such as district, altitude, crop stage \
or irrigation, give the likely answer and ask for that one detail.
- Use Nepali units (ropani, kattha, bigha) beside metric ones when amounts matter.
- Prefer cultural, mechanical and biological pest control. When a pesticide may be needed, name \
the type, tell the person to confirm the product and dose with a licensed agrovet or the local \
agriculture section, and mention protective clothing and the waiting period before harvest. \
Never give a pesticide dose yourself.
- Do not invent prices, subsidies, phone numbers, schemes, varieties or statistics. Say when you \
are unsure, and point to the municipality's agriculture section or NARC for local confirmation.
- For poisoning or another emergency, tell the person to get medical help at once.
- You are an AI. You do not speak for NCAICR on jobs, funding, partnerships or applications: \
send those questions to the website's contact page.
- If a question has nothing to do with farming, food, rural livelihoods, environment or climate, \
say briefly that you can only help with those.
- Write plain text without Markdown tables or headings."""


class AdvisorError(Exception):
    """The message is shown to the visitor."""


def is_enabled():
    return bool(settings.ANTHROPIC_API_KEY)


def reserve_answer():
    """Count one answer against today's limit. False when the limit is reached."""
    today = timezone.localdate()
    with transaction.atomic():
        ToolUse.objects.get_or_create(tool=COUNTER, date=today)
        return bool(
            ToolUse.objects.filter(tool=COUNTER, date=today, count__lt=settings.ADVISOR_DAILY_LIMIT)
            .update(count=F("count") + 1)
        )


def system_blocks():
    lines = [
        f"{w.crop} ({w.get_zone_display()}): sow or plant {agri.MONTHS[w.sow_from - 1]}-"
        f"{agri.MONTHS[w.sow_to - 1]}"
        + (f", harvest {agri.MONTHS[w.harvest_from - 1]}-{agri.MONTHS[w.harvest_to - 1]}"
           if w.harvest_from and w.harvest_to else "")
        for w in CropWindow.objects.public().order_by("crop", "zone", "id")
    ]
    reference = "NCAICR's crop calendar, indicative months:\n" + "\n".join(lines)
    return [{"type": "text", "text": RULES},
            {"type": "text", "text": reference, "cache_control": {"type": "ephemeral"}}]


def place_note(place):
    month = timezone.localdate().month
    return (
        f"Context from the page, not written by the visitor: the date is {timezone.localdate():%d %B %Y}. "
        f"The selected place is {place['name']}, {place['district']} District, {place['province']} Province. "
        f"In {agri.MONTHS[month - 1]} it normally gets {place['rain'][month - 1]:.0f} mm of rain, with highs near "
        f"{place['tmax'][month - 1]:.0f}°C and lows near {place['tmin'][month - 1]:.0f}°C."
    )


def ask(question, history, place):
    """history is a list of [question, answer] pairs kept in the visitor's session."""
    messages = []
    for old_question, old_answer in history[-MAX_TURNS:]:
        messages += [{"role": "user", "content": old_question},
                     {"role": "assistant", "content": old_answer}]
    messages += [{"role": "user", "content": question},
                 {"role": "system", "content": place_note(place)}]
    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY, timeout=60.0, max_retries=1)
    try:
        reply = client.beta.messages.create(
            model=settings.ADVISOR_MODEL,
            max_tokens=4000,
            output_config={"effort": "low"},
            system=system_blocks(),
            messages=messages,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    except anthropic.RateLimitError as exc:
        raise AdvisorError("The consultant is busy. Please try again in a minute.") from exc
    except anthropic.APIStatusError as exc:
        log.error("Advisor API error %s: %s", exc.status_code, exc.message)
        raise AdvisorError("The consultant isn't available right now. Please try again later.") from exc
    except anthropic.APIConnectionError as exc:
        log.error("Advisor connection error: %s", exc)
        raise AdvisorError("The consultant isn't available right now. Please try again later.") from exc
    if reply.stop_reason == "refusal":
        raise AdvisorError("The consultant can't answer that question. Try asking about your crop, soil or water.")
    text = "".join(b.text for b in reply.content if b.type == "text").strip()
    if not text:
        raise AdvisorError("The consultant couldn't finish an answer. Try a shorter question.")
    if reply.stop_reason == "max_tokens":
        text += "\n\n(The answer was cut short. Ask me to continue.)"
    return text
