from django.conf import settings
from django.utils import timezone

from .models import Application, Message, Page, SiteSettings


def site(request):
    context = {"site": SiteSettings.objects.first(), "year": timezone.localdate().year,
               "static_site": settings.STATIC_SITE}
    if request.path.startswith("/panel/"):
        if request.user.is_authenticated and request.user.is_staff:
            context["open_messages"] = Message.objects.filter(is_done=False).count()
            if request.user.has_perm("core.view_application"):
                context["new_applications"] = Application.objects.filter(status="new").count()
    else:
        context["footer_pages"] = Page.objects.public().filter(in_footer=True)
    return context
