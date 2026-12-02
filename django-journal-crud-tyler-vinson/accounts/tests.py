from django.test import TestCase

from django.contrib.auth import get_user_model
from django.urls import reverse


User = get_user_model()


class AccountFlowTests(TestCase):
    def test_sign_up_creates_and_logs_in_user(self):
        response = self.client.post(
            reverse("sign-up"),
            {
                "first_name": "Maya",
                "last_name": "Chen",
                "username": "mayachen",
                "email": "maya@example.com",
                "password1": "W!de-Skies-9834-Maple",
                "password2": "W!de-Skies-9834-Maple",
            },
        )

        self.assertRedirects(response, reverse("entry-list"))
        user = User.objects.get(username="mayachen")
        self.assertEqual(user.email, "maya@example.com")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_login_and_post_logout(self):
        user = User.objects.create_user(username="jules", password="Good-Passphrase-553!")

        self.assertTrue(self.client.login(username="jules", password="Good-Passphrase-553!"))
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)

        response = self.client.post(reverse("logout"))

        self.assertRedirects(response, reverse("login"))
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertRedirects(self.client.get(reverse("home")), f"{reverse('login')}?next=/")
