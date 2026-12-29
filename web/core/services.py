"""Small helpers shared by the public site and the panel."""
import io
import logging
from pathlib import PurePath

from django.conf import settings
from django.core.cache import cache
from django.core.files.base import ContentFile
from django.core.mail import send_mail
from django.db.models import F
from django.utils import timezone
from PIL import Image, ImageOps

from .models import Activity, SiteSettings, ToolUse

log = logging.getLogger(__name__)
Image.MAX_IMAGE_PIXELS = 60_000_000


def client_ip(request):
    header = settings.CLIENT_IP_HEADER
    if header:
        value = request.headers.get(header, "").split(",")[-1].strip()
        if value:
            return value[:64]
    return request.META.get("REMOTE_ADDR", "unknown")


def too_many(request, name, limit, seconds):
    """True when this visitor has done `name` more than `limit` times."""
    key = f"rate:{name}:{client_ip(request)}"
    cache.add(key, 0, seconds)
    try:
        return cache.incr(key) > limit
    except ValueError:  # it expired in between
        return False


def count_tool(name):
    today = timezone.localdate()
    ToolUse.objects.get_or_create(tool=name, date=today)
    ToolUse.objects.filter(tool=name, date=today).update(count=F("count") + 1)


def record(user, action):
    Activity.objects.create(user=user.get_full_name() or user.get_username(), action=action[:250])


def notify_office(subject, body, reply_to=None):
    """Email the office if email is set up. A mail failure never loses a form."""
    if not settings.EMAIL_HOST:
        return
    office = SiteSettings.objects.first()
    try:
        send_mail(" ".join(subject.split()), body, settings.DEFAULT_FROM_EMAIL, [office.email])
    except Exception:  # noqa: BLE001 - the record is already saved in the panel
        log.exception("Could not send the notification email")


def shrink_photo(upload, longest=1600):
    """Resize and re-encode a photo. This also drops GPS and camera details."""
    with Image.open(upload) as image:
        image = ImageOps.exif_transpose(image)
        image.thumbnail((longest, longest))
        image = image.convert("RGBA" if "A" in image.getbands() or "transparency" in image.info else "RGB")
        out = io.BytesIO()
        image.save(out, "WEBP", quality=84)
    stem = PurePath(upload.name).stem[:50] or "photo"
    return ContentFile(out.getvalue(), name=f"{stem}.webp")
