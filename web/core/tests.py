import datetime as dt
import io
import tempfile
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock

from django.conf import settings
from django.contrib.auth.models import User
from django.core import signing
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from . import advisor, agri
from . import models as m
from .panel import SECTIONS
from .templatetags.ncaicr import markdown

TEMP = tempfile.TemporaryDirectory()


def jpeg():
    out = io.BytesIO()
    exif = Image.Exif()
    exif[0x010F] = "SecretCamera"
    Image.new("RGB", (2400, 1200), "green").save(out, "JPEG", exif=exif)
    return SimpleUploadedFile("field photo.jpg", out.getvalue(), "image/jpeg")


def forecast(rain=0.0, tmax=30.0, tmin=15.0, gust=20.0, days=14):
    return [{"date": dt.date(2027, 1, 1) + dt.timedelta(n), "rain": rain, "chance": 10, "tmax": tmax,
             "tmin": tmin, "gust": gust} for n in range(days)]


class CalculationTests(SimpleTestCase):
    def test_radiation_matches_fao_example_8(self):
        # FAO 56, example 8: 20 degrees south on 3 September gives 32.2 MJ/m2/day.
        self.assertAlmostEqual(agri.extraterrestrial_radiation(-20, 246), 32.2, delta=0.1)

    def test_reference_water_use_matches_fao_example_20(self):
        # FAO 56, example 20: Lyon in July, 26.6 and 14.8 degrees, gives 5.0 mm/day.
        self.assertAlmostEqual(agri.reference_et(45.72, 7, 26.6, 14.8), 5.0, delta=0.1)

    def test_fertiliser_supplies_exactly_the_dose(self):
        r = agri.fertiliser(10000, 100, 30, 30)
        self.assertAlmostEqual(r["urea"] * 0.46 + r["dap"] * 0.18, 100)
        self.assertAlmostEqual(r["dap"] * 0.46, 30)
        self.assertAlmostEqual(r["mop"] * 0.60, 30)

    def test_fertiliser_never_gives_negative_urea(self):
        r = agri.fertiliser(10000, 10, 60, 0)
        self.assertEqual(r["urea"], 0)
        self.assertGreater(r["extra_n"], 0)

    def test_land_units_agree(self):
        u = {k: v[1] for k, v in agri.LAND_UNITS.items()}
        self.assertAlmostEqual(u["aana"] * 16, u["ropani"], places=2)
        self.assertAlmostEqual(u["kattha"] * 20, u["bigha"], places=2)
        self.assertAlmostEqual(u["dhur"] * 20, u["kattha"], places=2)

    def test_months_wrap_over_new_year(self):
        self.assertEqual(agri.months_between(11, 2), [11, 12, 1, 2])
        self.assertEqual(agri.months_between(3, 3), [3])
        self.assertEqual(agri.months_between(None, None), [])

    def test_solar_pump(self):
        # 10 m3 lifted 10 m needs 272.5 Wh.
        r = agri.solar_pump(10000, 10, 5, pump_eff=0.5, system_eff=1)
        self.assertAlmostEqual(r["hydraulic_wh"], 272.5)
        self.assertAlmostEqual(r["watts"], 109)

    def test_rain_covers_wheat_in_july(self):
        r = agri.irrigation(agri.get_place("itahari"), 7, "wheat", "mid", "surface", 1000)
        self.assertEqual(r["litres_day"], 0)

    def test_climate_records_are_complete(self):
        for p in agri.places():
            self.assertEqual([len(p[k]) for k in ("rain", "tmax", "tmin")], [12, 12, 12])
            self.assertTrue(all(hi > lo for hi, lo in zip(p["tmax"], p["tmin"])))

    def test_warnings(self):
        def level(name, **kw):
            return next(r["level"] for r in agri.assess(forecast(**kw)) if r["name"] == name)
        self.assertEqual(level("Flood and landslide", rain=139.9), "watch")
        self.assertEqual(level("Flood and landslide", rain=140), "high")
        self.assertEqual(level("Heat", tmax=34.9), "low")
        self.assertEqual(level("Heat", tmax=40), "high")
        self.assertEqual(level("Cold and frost", tmin=4), "watch")
        self.assertEqual(level("Cold and frost", tmin=-1), "high")
        self.assertEqual(level("Dry spell", rain=1), "low")
        self.assertEqual(level("Dry spell", rain=0, days=8), "watch")
        self.assertEqual(level("Strong wind", gust=None), "low")

    def test_forecast_parser_skips_empty_days(self):
        payload = {"daily": {"time": ["2027-01-01", "2027-01-02"], "precipitation_sum": [2.5, None],
                             "precipitation_probability_max": [40, None], "temperature_2m_max": [22, None],
                             "temperature_2m_min": [9, None], "wind_gusts_10m_max": [None, None]}}
        self.assertEqual(len(agri.parse_forecast(payload)), 1)

    def test_markdown_drops_scripts(self):
        html = markdown('**Hi** <script>alert(1)</script> [x](javascript:alert(1)) <img src=x onerror=y>')
        self.assertIn("<strong>Hi</strong>", html)
        for bad in ("<script", "javascript:", "onerror", "<img"):
            self.assertNotIn(bad, html)


@override_settings(MEDIA_ROOT=Path(TEMP.name) / "media", PRIVATE_ROOT=Path(TEMP.name) / "private",
                   PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
                   SECURE_SSL_REDIRECT=False)
class SiteCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("setup_site", stdout=io.StringIO())
        cls.owner = User.objects.create_superuser("boss", password="x")
        cls.editor = User.objects.create_user("editor", password="x", is_staff=True)

    def setUp(self):
        cache.clear()
        patcher = mock.patch("core.agri.requests.get", side_effect=agri.requests.ConnectionError)
        patcher.start()
        self.addCleanup(patcher.stop)

    def stamp(self, age=60):
        with mock.patch("time.time", return_value=__import__("time").time() - age):
            return signing.dumps(int(__import__("time").time()), salt="form")


class PublicTests(SiteCase):
    def test_every_public_page_opens(self):
        body = self.client.get("/sitemap.xml").content.decode()
        paths = [p.split("</loc>")[0].replace("http://testserver", "") for p in body.split("<loc>")[1:]]
        self.assertGreater(len(paths), 20)
        for path in [*paths, "/gallery/", "/robots.txt", "/tools/climate-risk/?place=nope",
                     "/tools/crop-calendar/?zone=midhill&kind=cereal&month=3",
                     "/tools/crop-calendar/?zone=x&month=99", "/news/?q=water&page=9"]:
            with self.subTest(path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_old_links_redirect(self):
        self.assertRedirects(self.client.get("/team.html"), "/team/", 301)
        self.assertEqual(self.client.get("/other.html").status_code, 404)

    def test_climate_page_with_forecast(self):
        with mock.patch("core.agri.fetch_forecast", return_value=forecast(rain=150)):
            page = self.client.get("/tools/climate-risk/")
        self.assertContains(page, "140 mm or more in a day")

    def test_calculators(self):
        page = self.client.get("/tools/fertiliser/", {"crop": "rice-irrigated", "area": 1, "unit": "hectare"})
        self.assertContains(page, "65.2")  # DAP
        page = self.client.get("/tools/fertiliser/", {"crop": "custom", "area": 1, "unit": "hectare"})
        self.assertContains(page, "from your soil test")
        page = self.client.get("/tools/irrigation/", {
            "place": "itahari", "month": 3, "crop": "wheat", "stage": "mid", "area": 10, "unit": "kattha",
            "method": "drip", "flow": 40})
        self.assertContains(page, "Pump time each week")
        page = self.client.get("/tools/solar-pump/", {"litres": 20000, "head": 15, "sun": 4.5, "pump_eff": 40})
        self.assertContains(page, "606")

    def test_drafts_are_hidden_from_visitors(self):
        post = m.Post.objects.create(title="Secret draft", body="x", is_published=False)
        self.assertEqual(self.client.get(post.get_absolute_url()).status_code, 404)
        self.assertNotContains(self.client.get("/news/"), "Secret draft")
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get(post.get_absolute_url()).status_code, 200)

    def test_contact(self):
        data = {"name": "Ram", "email": "ram@example.org", "subject": "Hello", "body": "Hi"}
        self.client.post("/contact/", {**data, "stamp": self.stamp(0)})
        self.client.post("/contact/", {**data, "stamp": self.stamp(), "website": "spam"})
        self.client.post("/contact/", data)
        self.assertEqual(m.Message.objects.count(), 0)
        self.client.post("/contact/", {**data, "stamp": self.stamp()})
        self.assertEqual(m.Message.objects.count(), 1)

    def test_media_stays_in_its_folder(self):
        for path in ("/media/../private/x", "/media/%2e%2e/private/x", "/media//etc/passwd", "/media/team"):
            self.assertEqual(self.client.get(path).status_code, 404)


class PagesCopyTests(SiteCase):
    def test_copy_has_no_dead_forms_or_server_links(self):
        with tempfile.TemporaryDirectory() as folder:
            call_command("export_site", url="https://x.example/NCAICR/", out=Path(folder), stdout=io.StringIO())
            pages = {p.relative_to(folder).as_posix(): p.read_text() for p in Path(folder).rglob("*.html")}
        self.assertGreater(len(pages), 40)
        for name, text in pages.items():
            for bad in ('method="post"', "localhost", "/panel/", 'href="/"'):
                self.assertNotIn(bad, text, name)
        self.assertIn("mailto:ncaicr.org@gmail.com?subject=Internship",
                      pages["opportunities/internship-applications/index.html"])
        self.assertIn("url=contact/", pages["contact.html"])
        self.assertIn('href="/NCAICR/static/site.css"', pages["404.html"])


class ApplicationTests(SiteCase):
    def apply(self, kind="internship", cv=b"%PDF-1.4 test", name="cv.pdf", **extra):
        opening = m.Opening.objects.get(kind=kind)
        return self.client.post(opening.get_absolute_url(), {
            "name": "Sita", "email": "sita@example.org", "phone": "98", "address": "Itahari",
            "institution": "College", "field_of_study": "Agriculture", "level": "Other", "skills": "=1+1",
            "motivation": "Learn", "availability": "Now", "consent": "on", "stamp": self.stamp(),
            "cv": SimpleUploadedFile(name, cv), **extra})

    def test_apply_and_review(self):
        self.assertRedirects(self.apply(), "/opportunities/received/")
        item = m.Application.objects.get()
        self.assertTrue(Path(item.cv.path).is_relative_to(settings.PRIVATE_ROOT))
        self.assertEqual(self.client.get("/media/" + item.cv.name).status_code, 404)

        pages = [reverse("panel_applications"), reverse("panel_application", args=[item.pk]),
                 reverse("panel_cv", args=[item.pk])]
        for page in pages:
            self.assertEqual(self.client.get(page).status_code, 302)
        self.client.force_login(self.editor)
        for page in pages:
            self.assertEqual(self.client.get(page).status_code, 403)
        self.client.force_login(self.owner)
        for page in pages:
            self.assertEqual(self.client.get(page).status_code, 200)
        cv = self.client.get(pages[2])
        self.assertIn("attachment", cv["Content-Disposition"])
        cv.close()

        self.client.post(pages[1], {"status": "accepted", "notes": ""})
        item.refresh_from_db()
        self.assertEqual(item.status, "accepted")
        sheet = self.client.get(pages[0] + "?export=csv").content.decode()
        self.assertIn("'=1+1", sheet)

        opening = reverse("panel_delete", args=["openings", item.opening_id])
        self.client.post(opening)
        self.assertTrue(m.Opening.objects.filter(pk=item.opening_id).exists())
        path = Path(item.cv.path)
        self.client.post(reverse("panel_application_delete", args=[item.pk]))
        self.assertFalse(path.exists())

    def test_bad_applications(self):
        self.apply(name="cv.exe")
        self.apply(cv=b"MZ not a pdf")
        self.apply(consent="")
        self.apply(kind="lab")  # no theme chosen
        self.assertEqual(m.Application.objects.count(), 0)
        m.Opening.objects.filter(kind="internship").update(deadline=dt.date(2020, 1, 1))
        self.apply()
        self.assertEqual(m.Application.objects.count(), 0)
        self.apply(kind="lab", theme=m.LabTheme.objects.first().pk)
        self.assertEqual(m.Application.objects.count(), 1)


class PanelTests(SiteCase):
    def test_visitors_are_sent_to_login(self):
        for path in ("/panel/", "/panel/c/posts/", "/panel/settings/", "/panel/people/", "/panel/messages/"):
            self.assertRedirects(self.client.get(path), f"/panel/login/?next={path}")

    def test_every_section_opens_and_saves(self):
        self.client.force_login(self.owner)
        for path in ("/panel/", "/panel/settings/", "/panel/people/", "/panel/people/new/", "/panel/password/",
                     "/panel/messages/", "/panel/c/posts/new/"):
            self.assertEqual(self.client.get(path).status_code, 200, path)
        for key, section in SECTIONS.items():
            with self.subTest(key):
                self.assertEqual(self.client.get(f"/panel/c/{key}/").status_code, 200)
                self.assertEqual(self.client.get(f"/panel/c/{key}/new/").status_code, 200)
                item = section["model"].objects.first()
                if item is None:
                    continue
                page = self.client.get(f"/panel/c/{key}/{item.pk}/")
                form = page.context["form"]
                data = {}
                for f in form:
                    kind = getattr(f.field.widget, "input_type", "")
                    if kind == "file" or (kind == "checkbox" and not f.value()):
                        continue
                    value = f.value() if kind in ("select", "checkbox") else f.field.widget.format_value(f.value())
                    data[f.html_name] = "" if value is None else value
                self.assertRedirects(self.client.post(f"/panel/c/{key}/{item.pk}/", data), f"/panel/c/{key}/")
                self.client.post(f"/panel/c/{key}/{item.pk}/toggle/")
                item.refresh_from_db()
                self.assertFalse(item.is_published)

    def test_quick_post_with_photo(self):
        self.client.force_login(self.editor)
        self.client.post("/panel/", {"title": "Field day", "body": "We met.", "photo": jpeg()})
        post = m.Post.objects.get(title="Field day")
        self.assertTrue(post.is_published)
        raw = Path(post.photo.path).read_bytes()
        self.assertNotIn(b"SecretCamera", raw)
        with Image.open(io.BytesIO(raw)) as image:
            self.assertEqual((image.format, image.size), ("WEBP", (1600, 800)))
        self.assertContains(self.client.get("/"), "Field day")
        self.client.post("/panel/", {"title": "Bad", "body": "x", "photo": SimpleUploadedFile("a.jpg", b"no")})
        self.assertFalse(m.Post.objects.filter(title="Bad").exists())

    def test_editors_cannot_manage_people_or_settings(self):
        self.client.force_login(self.editor)
        for path in ("/panel/settings/", "/panel/people/", "/panel/people/new/", f"/panel/people/{self.owner.pk}/"):
            self.assertEqual(self.client.get(path).status_code, 403)

    def test_staff_logins(self):
        self.client.force_login(self.owner)
        data = {"username": "niru", "role": "editor", "applications": "on", "is_active": "on"}
        self.client.post("/panel/people/new/", {**data, "password": "short"})
        self.assertFalse(User.objects.filter(username="niru").exists())
        self.client.post("/panel/people/new/", {**data, "password": "rice-field-2083"})
        user = User.objects.get(username="niru")
        self.assertTrue(user.has_perm("core.view_application") and not user.is_superuser)
        self.client.post(f"/panel/people/{self.owner.pk}/", {"username": "boss", "role": "editor", "is_active": "on"})
        self.owner.refresh_from_db()
        self.assertTrue(self.owner.is_superuser)  # the last owner can't be demoted

    def test_login_limit(self):
        for _ in range(10):
            self.client.post("/panel/login/", {"username": "boss", "password": "bad"})
        self.client.post("/panel/login/", {"username": "boss", "password": "x"})
        self.assertNotIn("_auth_user_id", self.client.session)


@override_settings(ANTHROPIC_API_KEY="test-key", ADVISOR_DAILY_LIMIT=2, ADVISOR_VISITOR_LIMIT=5)
class AdvisorTests(SiteCase):
    url = "/tools/ai-consultant/"

    def ask(self, text="Why is my wheat yellow?"):
        return self.client.post(self.url, {"question": text, "place": "pokhara"}, follow=True)

    def reply(self, text="Check <b>nitrogen</b>.", stop="end_turn"):
        return NS(stop_reason=stop, content=[NS(type="thinking"), NS(type="text", text=text)])

    def test_answers_are_kept_and_escaped(self):
        with mock.patch("core.advisor.anthropic.Anthropic") as client:
            create = client.return_value.beta.messages.create
            create.return_value = self.reply()
            self.assertContains(self.ask(), "Check &lt;b&gt;nitrogen")
            self.ask("And water?")
        sent = create.call_args.kwargs["messages"]
        self.assertEqual([x["role"] for x in sent], ["user", "assistant", "user", "system"])
        self.assertIn("Pokhara", sent[-1]["content"])

    def test_daily_limit(self):
        with mock.patch("core.views.TOOLS"), mock.patch("core.advisor.ask", return_value="ok") as ask:
            for _ in range(3):
                page = self.ask()
        self.assertEqual(ask.call_count, 2)
        self.assertContains(page, "today&#x27;s limit")

    def test_refusal_keeps_the_question(self):
        with mock.patch("core.advisor.anthropic.Anthropic") as client:
            client.return_value.beta.messages.create.return_value = self.reply("", "refusal")
            page = self.ask("Odd question")
        self.assertContains(page, "Odd question")
        self.assertNotIn("chat", self.client.session)

    def test_request_is_accepted_by_the_real_sdk(self):
        """The SDK builds and sends the request, and a stand-in server replies."""
        import json

        from anthropic import Anthropic, DefaultHttpxClient
        import httpx2

        seen = {}

        def server(request):
            seen.update(json.loads(request.content), beta=request.headers["anthropic-beta"])
            return httpx2.Response(200, json={
                "id": "msg_1", "type": "message", "role": "assistant", "model": "m", "stop_reason": "end_turn",
                "stop_sequence": None, "content": [{"type": "text", "text": "Fine"}],
                "usage": {"input_tokens": 1, "output_tokens": 1}})

        real = Anthropic(api_key="k", http_client=DefaultHttpxClient(transport=httpx2.MockTransport(server)))
        with mock.patch("core.advisor.anthropic.Anthropic", return_value=real):
            self.assertEqual(advisor.ask("Hi", [], agri.get_place("itahari")), "Fine")
        self.assertEqual((seen["fallbacks"], seen["output_config"]), ("default", {"effort": "low"}))

    @override_settings(ANTHROPIC_API_KEY="")
    def test_switched_off_without_a_key(self):
        self.assertContains(self.client.get(self.url), "opens soon")
