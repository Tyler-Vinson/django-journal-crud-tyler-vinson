from django.test import TestCase

from io import StringIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.urls import reverse

from .models import JournalEntry


User = get_user_model()


class JournalOwnershipTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.alice = User.objects.create_user(username="alice", password="passphrase-123")
        cls.bob = User.objects.create_user(username="bob", password="passphrase-456")
        cls.alice_entry = JournalEntry.objects.create(
            owner=cls.alice,
            title="Alice's private note",
            body="A note only Alice should see.",
        )
        cls.bob_entry = JournalEntry.objects.create(
            owner=cls.bob,
            title="Bob's private note",
            body="A note only Bob should see.",
        )

    def test_journal_pages_require_login(self):
        response = self.client.get(reverse("entry-list"))

        self.assertRedirects(response, f"{reverse('login')}?next=/journal/")

    def test_users_only_see_their_own_entries(self):
        self.client.force_login(self.alice)

        response = self.client.get(reverse("entry-list"))

        self.assertContains(response, "Alice&#x27;s private note")
        self.assertNotContains(response, "Bob&#x27;s private note")

    def test_owner_can_create_read_update_and_delete_entry(self):
        self.client.force_login(self.alice)

        create_response = self.client.post(
            reverse("entry-create"),
            {
                "title": "A new page",
                "body": "Writing something worth keeping.",
                "owner": self.bob.pk,
            },
        )
        created_entry = JournalEntry.objects.get(title="A new page")
        self.assertEqual(created_entry.owner, self.alice)
        self.assertRedirects(
            create_response,
            reverse("entry-detail", kwargs={"pk": created_entry.pk}),
        )
        self.assertContains(self.client.get(created_entry.get_absolute_url()), "Writing something worth keeping.")

        update_response = self.client.post(
            reverse("entry-update", kwargs={"pk": created_entry.pk}),
            {"title": "An edited page", "body": "The updated words."},
        )
        self.assertRedirects(
            update_response,
            reverse("entry-detail", kwargs={"pk": created_entry.pk}),
        )
        created_entry.refresh_from_db()
        self.assertEqual(created_entry.title, "An edited page")
        self.assertEqual(created_entry.body, "The updated words.")

        delete_response = self.client.post(
            reverse("entry-delete", kwargs={"pk": created_entry.pk})
        )
        self.assertRedirects(delete_response, reverse("entry-list"))
        self.assertFalse(JournalEntry.objects.filter(pk=created_entry.pk).exists())

    def test_invalid_entry_form_does_not_create_entry(self):
        self.client.force_login(self.alice)

        response = self.client.post(
            reverse("entry-create"),
            {"title": "", "body": ""},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required.")
        self.assertFalse(JournalEntry.objects.filter(owner=self.alice, title="").exists())

    def test_other_user_cannot_read_update_or_delete_entry(self):
        self.client.force_login(self.bob)
        entry_id = self.alice_entry.pk

        for route_name in ("entry-detail", "entry-update", "entry-delete"):
            response = self.client.get(reverse(route_name, kwargs={"pk": entry_id}))
            self.assertEqual(response.status_code, 404)

        update_response = self.client.post(
            reverse("entry-update", kwargs={"pk": entry_id}),
            {"title": "Stolen", "body": "Not allowed"},
        )
        self.assertEqual(update_response.status_code, 404)

        delete_response = self.client.post(
            reverse("entry-delete", kwargs={"pk": entry_id})
        )
        self.assertEqual(delete_response.status_code, 404)
        self.assertTrue(JournalEntry.objects.filter(pk=entry_id).exists())

    def test_moderator_group_can_read_and_update_other_users_entries(self):
        call_command("setup_roles", stdout=StringIO())
        moderator_group = Group.objects.get(name="Journal Moderators")
        self.bob.groups.add(moderator_group)
        self.bob = User.objects.get(pk=self.bob.pk)
        self.client.force_login(self.bob)

        list_response = self.client.get(reverse("entry-list"))
        self.assertContains(list_response, "Alice&#x27;s private note")
        self.assertContains(list_response, "Bob&#x27;s private note")
        self.assertContains(list_response, "By alice")

        response = self.client.post(
            reverse("entry-update", kwargs={"pk": self.alice_entry.pk}),
            {"title": "Moderated entry", "body": "Updated by a moderator."},
        )

        self.assertRedirects(
            response,
            reverse("entry-detail", kwargs={"pk": self.alice_entry.pk}),
        )
        self.alice_entry.refresh_from_db()
        self.assertEqual(self.alice_entry.title, "Moderated entry")

    def test_moderator_permission_is_granted_to_group(self):
        call_command("setup_roles", stdout=StringIO())

        permission = Permission.objects.get(
            content_type__app_label="journal",
            codename="moderate_journal_entries",
        )
        group = Group.objects.get(name="Journal Moderators")

        self.assertIn(permission, group.permissions.all())
