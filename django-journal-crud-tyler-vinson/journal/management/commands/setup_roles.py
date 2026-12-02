from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create the Journal Moderators group and grant its moderation permission."

    def handle(self, *args, **options):
        try:
            permission = Permission.objects.get(
                content_type__app_label="journal",
                codename="moderate_journal_entries",
            )
        except Permission.DoesNotExist as exc:
            raise CommandError(
                "Moderation permission is missing. Run migrations first."
            ) from exc

        group, _ = Group.objects.get_or_create(name="Journal Moderators")
        group.permissions.add(permission)
        self.stdout.write(
            self.style.SUCCESS(
                'The "Journal Moderators" group is ready. Add moderator users through the admin.'
            )
        )
