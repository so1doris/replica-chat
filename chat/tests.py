from tempfile import TemporaryDirectory

from django.contrib.auth.models import User
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings


class ChatScenarios(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user("Анна")
        cls.reader = User.objects.create_user("Иван")

    def setUp(self):
        self.client.force_login(self.author)

    def test_second_session_receives_each_message_once(self):
        reader = Client()
        reader.force_login(self.reader)
        response = self.client.post("/messages/", {"text": "Занятие началось"})
        self.assertEqual(response.status_code, 201)
        batch = reader.get("/messages/", {"after_id": 0}).json()
        self.assertIn("Занятие началось", batch["html"])
        self.assertIn("Анна", batch["html"])
        self.assertEqual(reader.get("/messages/", {"after_id": batch["cursor"]}).json()["html"], "")

    def test_archive_finds_russian_text_and_author_ignoring_case(self):
        self.client.post("/messages/", {"text": "ВСТРЕЧА [1]"})
        page = self.client.get("/search/", {"q": "встреча [1]", "author": "анна"})
        self.assertContains(page, "ВСТРЕЧА [1]")
        self.assertNotContains(self.client.get("/search/", {"q": "доклад"}), "ВСТРЕЧА [1]")

    def test_guest_cannot_send_and_member_cannot_access_admin(self):
        self.assertEqual(Client().post("/messages/", {"text": "Привет"}).status_code, 403)
        self.assertEqual(self.client.get("/admin/").status_code, 302)

    def test_blank_message_and_invalid_upload(self):
        self.assertEqual(self.client.post("/messages/", {"text": "  "}).status_code, 400)
        wrong = SimpleUploadedFile("file.txt", b"example")
        self.assertEqual(self.client.post("/messages/", {"file": wrong}).status_code, 400)

    def test_document_can_be_downloaded(self):
        with TemporaryDirectory() as temp, override_settings(MEDIA_ROOT=temp):
            file = SimpleUploadedFile("plan.pdf", b"%PDF-1.4\nexample")
            self.assertEqual(self.client.post("/messages/", {"file": file}).status_code, 201)
            from .models import Attachment
            response = self.client.get(f"/files/{Attachment.objects.get().pk}/")
            self.assertIn("attachment", response["Content-Disposition"])
            self.assertEqual(b"".join(response.streaming_content), b"%PDF-1.4\nexample")

    def test_feedback_validates_email_and_passes_message_to_mail_backend(self):
        invalid = self.client.post("/feedback/", {"email": "no-address", "body": "Вопрос"})
        self.assertContains(invalid, "errorlist")
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(self.client.post("/feedback/", {"email": "learner@example.org", "body": "Как найти файл?"}).status_code, 302)
        self.assertEqual(mail.outbox[0].reply_to, ["learner@example.org"])
        self.assertEqual(mail.outbox[0].body, "Как найти файл?")

    def test_blog_and_registration(self):
        guest = Client()
        registration = guest.post("/register/", {"username": "Павел", "email": "p@example.org",
                                                  "password1": "Pine-hill-593!", "password2": "Pine-hill-593!"})
        self.assertRedirects(registration, "/")
        self.assertContains(guest.get("/profile/"), "Павел")
        self.assertContains(guest.get("/blog/documents/"), "Документы в переписке")
        self.assertContains(guest.get("/search/", {"q": "ДОКУМЕНТЫ"}), "Документы в переписке")
        self.assertEqual(guest.get("/blog/unknown/").status_code, 404)
