"""Regression checks for Apiary.PH's client-side email draft contact form."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ContactEmailDraftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.js = (ROOT / "assets/js/script.js").read_text(encoding="utf-8")

    def test_form_explains_that_messages_are_not_automatically_sent(self):
        self.assertIn("Nothing is sent until you review and send the draft there.", self.html)
        self.assertIn('Open Email Draft 🐝</button>', self.html)
        self.assertNotIn("we'll get back to you as soon as possible", self.html)

    def test_hint_is_connected_to_form_for_assistive_technology(self):
        self.assertRegex(self.html, r'<form[^>]+id="contactForm"[^>]+aria-describedby="contact-email-hint"')
        self.assertRegex(self.html, r'<p[^>]+id="contact-email-hint"[^>]*>[^<]*press Send in your email app')

    def test_existing_input_fields_remain_named_and_labeled(self):
        for field_id, field_name in (("cf-name", "name"), ("cf-email", "email"),
                                     ("cf-phone", "phone"), ("cf-address", "address"),
                                     ("cf-note", "note")):
            with self.subTest(field=field_name):
                self.assertIn(f'for="{field_id}"', self.html)
                self.assertRegex(self.html, fr'id="{field_id}"[^>]*name="{field_name}"')

    def test_handler_remains_client_side_mailto_with_no_form_submission(self):
        self.assertIn("e.preventDefault()", self.js)
        self.assertIn("const draftUrl = 'mailto:heraldbebis@gmail.com?subject='", self.js)
        self.assertIn("window.location.href = draftUrl;", self.js)
        self.assertNotIn("fetch(", self.js)
        self.assertIn("encodeURIComponent(", self.js)

    def test_oversized_draft_cannot_silently_truncate_user_message(self):
        self.assertIn('id="contact-draft-status" role="status" aria-live="polite" hidden', self.html)
        self.assertIn("if (draftUrl.length > 1800)", self.js)
        self.assertIn("status.hidden = false;", self.js)
        self.assertIn("f.elements.namedItem('note').focus();", self.js)
        self.assertIn("Your form entries are preserved.", self.js)
        self.assertNotIn("f.reset()", self.js)


    def test_product_descriptions_avoid_unsupported_disease_treatment_claims(self):
        self.assertIn("Honey, whether pure or adulterated, contains sugars", self.html)
        self.assertIn("does not make honey sugar-free or a treatment for diabetes.", self.html)
        self.assertIn("Evidence for treating human diseases is limited", self.html)
        self.assertIn("may trigger allergic reactions", self.html)
        self.assertIn("propolis is not a substitute for established medical treatment.", self.html)
        self.assertNotIn("swapping refined sugar for pure raw honey can bring enormous health benefits", self.html)
        self.assertNotIn("Used for asthma, hay fever, liver disease", self.html)
        self.assertNotIn("Propolis and its extracts help treat various conditions", self.html)



    def test_reduced_motion_overrides_post_load_smooth_scrolling(self):
        css = (ROOT / "assets/css/style.css").read_text(encoding="utf-8")
        self.assertRegex(css, r"@media \(prefers-reduced-motion: reduce\)\s*\{\s*html, html\.smooth\s*\{\s*scroll-behavior: auto;")


    def test_light_surface_amber_text_meets_contrast_threshold(self):
        css = (ROOT / "assets/css/style.css").read_text(encoding="utf-8")
        def rgb(name):
            match = re.search(r"--" + name + r": #([0-9a-fA-F]{6});", css)
            self.assertIsNotNone(match)
            return tuple(int(match.group(1)[i:i+2], 16) / 255 for i in (0, 2, 4))
        def luminance(color):
            linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in color]
            return sum(v * w for v, w in zip(linear, (0.2126, 0.7152, 0.0722)))
        text = rgb("amber-text")
        white, honey = rgb("white"), rgb("honey")
        tint = tuple(0.8 * w + 0.2 * h for w, h in zip(white, honey))
        for background in (rgb("cream"), rgb("cream-2"), white, tint):
            light, dark = sorted((luminance(background), luminance(text)), reverse=True)
            self.assertGreaterEqual((light + 0.05) / (dark + 0.05), 4.5)
        for selector in (".eyebrow", ".card a", ".product p a", ".farm .dist", ".farm a"):
            self.assertRegex(css, r"(?m)^" + re.escape(selector) + r"\s*\{[^}]*color: var\(--amber-text\);")
        self.assertIn(".why .eyebrow { color: var(--honey); }", css)
        self.assertIn("outline: 3px solid var(--amber-deep)", css)


if __name__ == "__main__":
    unittest.main()
