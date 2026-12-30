import markdown as md
import nh3
from django import template
from django.templatetags.static import static
from django.utils.safestring import mark_safe

register = template.Library()
TAGS = {"p", "br", "strong", "em", "ul", "ol", "li", "a", "h2", "h3", "h4", "blockquote", "hr",
        "table", "thead", "tbody", "tr", "th", "td", "code"}


@register.filter
def markdown(text):
    """Staff write simple Markdown. Everything else is stripped, scripts included."""
    html = md.markdown(text or "", extensions=["nl2br", "sane_lists", "tables"])
    return mark_safe(nh3.clean(html, tags=TAGS, attributes={"a": {"href", "title"}},
                               url_schemes={"http", "https", "mailto", "tel"}))


@register.filter
def plain(text):
    return nh3.clean(md.markdown(text or ""), tags=set()).replace("&amp;", "&").strip()


@register.filter
def attr(obj, name):
    """Cell value for the panel's lists."""
    display = getattr(obj, f"get_{name}_display", None)
    value = display() if display else getattr(obj, name)
    return value() if callable(value) else value


@register.simple_tag
def art(*name):
    """The address of a drawing in static/art."""
    return static(f"art/{''.join(name)}.svg")
