from django.contrib.auth.views import LogoutView
from django.urls import path

from core import panel, tool_views, views

handler404 = "core.views.not_found"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("team/", views.team, name="team"),
    path("projects/", views.projects, name="projects"),
    path("projects/<slug:slug>/", views.project, name="project"),
    path("news/", views.news, name="news"),
    path("news/<slug:slug>/", views.post, name="post"),
    path("events/", views.events, name="events"),
    path("resources/", views.resources, name="resources"),
    path("gallery/", views.gallery, name="gallery"),
    path("lab/", views.lab, name="lab"),
    path("opportunities/", views.opportunities, name="opportunities"),
    path("opportunities/received/", views.applied, name="applied"),
    path("opportunities/<slug:slug>/", views.opening, name="opening"),
    path("contact/", views.contact, name="contact"),
    path("pages/<slug:slug>/", views.page, name="page"),
    path("robots.txt", views.robots),
    path("sitemap.xml", views.sitemap),
    path("media/<path:path>", views.media),
    path("<slug:name>.html", views.old_page),

    path("tools/", tool_views.index, name="tools"),
    path("tools/crop-calendar/", tool_views.crop_calendar, name="crop_calendar"),
    path("tools/climate-risk/", tool_views.climate, name="climate"),
    path("tools/ai-consultant/", tool_views.advisor, name="advisor"),
    path("tools/ai-consultant/clear/", tool_views.advisor_clear, name="advisor_clear"),
    path("tools/irrigation/", tool_views.irrigation, name="irrigation"),
    path("tools/fertiliser/", tool_views.fertiliser, name="fertiliser"),
    path("tools/solar-pump/", tool_views.solar, name="solar"),

    path("panel/", panel.home, name="panel_home"),
    path("panel/login/", panel.Login.as_view(), name="panel_login"),
    path("panel/logout/", LogoutView.as_view(), name="panel_logout"),
    path("panel/password/", panel.password, name="panel_password"),
    path("panel/applications/", panel.applications, name="panel_applications"),
    path("panel/applications/<int:pk>/", panel.application, name="panel_application"),
    path("panel/applications/<int:pk>/cv/", panel.application_cv, name="panel_cv"),
    path("panel/applications/<int:pk>/delete/", panel.application_delete, name="panel_application_delete"),
    path("panel/messages/", panel.inbox, name="panel_inbox"),
    path("panel/settings/", panel.site_settings, name="panel_settings"),
    path("panel/people/", panel.people, name="panel_people"),
    path("panel/people/new/", panel.person, name="panel_person_new"),
    path("panel/people/<int:pk>/", panel.person, name="panel_person"),
    path("panel/c/<slug:key>/", panel.item_list, name="panel_list"),
    path("panel/c/<slug:key>/new/", panel.item_edit, name="panel_new"),
    path("panel/c/<slug:key>/<int:pk>/", panel.item_edit, name="panel_edit"),
    path("panel/c/<slug:key>/<int:pk>/toggle/", panel.item_toggle, name="panel_toggle"),
    path("panel/c/<slug:key>/<int:pk>/delete/", panel.item_delete, name="panel_delete"),
]
