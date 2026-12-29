from django.contrib.contenttypes.models import ContentType
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from api.models import Image, Profile, Skill
from api.og_middleware import markdown_to_html


class MarkdownSanitizationTests(TestCase):
    def test_escapes_raw_html_and_script_tags(self):
        html = markdown_to_html("# Hello <script>alert(1)</script>\n\n<img src=x onerror=alert(2)>")
        self.assertNotIn("<script>", html)
        self.assertNotIn("<img src=x", html)
        self.assertIn("&lt;script&gt;", html)

    def test_blocks_javascript_urls(self):
        html = markdown_to_html("[click](javascript:alert(1))")
        self.assertNotIn("javascript:", html)
        self.assertIn('href="#"', html)

    def test_allows_safe_https_urls_and_code_blocks(self):
        md = "See [docs](https://example.com) and:\n\n```python\nprint('<ok>')\n```"
        html = markdown_to_html(md)
        self.assertIn('href="https://example.com"', html)
        self.assertIn("&lt;ok&gt;", html)


@override_settings(SECURE_SSL_REDIRECT=False)
class PortfolioAPISmokeTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.profile = Profile.objects.create(
            full_name="Test User",
            headline="Engineer",
            bio="Hello world",
            email="test@example.com",
        )

    def test_portfolio_data_endpoint(self):
        response = self.client.get("/api/portfolio-data/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("profile", response.data)
        self.assertIn("projects", response.data)
        self.assertEqual(response.data["profile"]["full_name"], "Test User")

    def test_sitemap_endpoint(self):
        response = self.client.get("/api/sitemap/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("application/xml", response["Content-Type"])
        self.assertIn("<urlset", response.content.decode("utf-8"))

    def test_llms_txt_endpoint(self):
        response = self.client.get("/api/llms.txt/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("# Test User", response.content.decode("utf-8"))

    def test_image_lookup_by_uuid(self):
        ct = ContentType.objects.get_for_model(Profile)
        img = Image.objects.create(
            content_type=ct,
            object_id=self.profile.pk,
            filename="sample.png",
            image_url="https://example.com/sample.png",
        )
        response = self.client.get(f"/api/images/{img.uuid}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["filename"], "sample.png")

    def test_skill_append_ordering(self):
        s1 = Skill.objects.create(profile=self.profile, name="Python")
        s2 = Skill.objects.create(profile=self.profile, name="Django")
        s1.refresh_from_db()
        s2.refresh_from_db()
        self.assertEqual(s1.order, 0)
        self.assertEqual(s2.order, 1)

    def test_contact_endpoint_throttling(self):
        payload = {
            "name": "Alice",
            "email": "alice@example.com",
            "subject": "Hi",
            "message": "Testing throttle",
        }
        for _ in range(5):
            res = self.client.post("/api/contact/", payload, format="json")
            self.assertEqual(res.status_code, 201)
        throttled = self.client.post("/api/contact/", payload, format="json")
        self.assertEqual(throttled.status_code, 429)
