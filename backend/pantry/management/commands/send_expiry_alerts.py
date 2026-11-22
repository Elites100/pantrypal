from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.core.management.base import BaseCommand

from pantry.models import PantryItem


class Command(BaseCommand):
    help = (
        "Email each user a list of pantry items that are expired or expiring soon. "
        "Run daily via cron, e.g.:  0 8 * * *  python manage.py send_expiry_alerts"
    )

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=3, help="Alert window in days (default 3)")

    def handle(self, *args, **options):
        days = options["days"]
        cutoff = date.today() + timedelta(days=days)
        sent = 0
        for user in get_user_model().objects.exclude(email=""):
            items = PantryItem.objects.filter(
                owner=user, expiration_date__isnull=False, expiration_date__lte=cutoff
            ).order_by("expiration_date")
            if not items:
                continue
            lines = []
            for i in items:
                d = i.days_until_expiry
                when = "EXPIRED" if d < 0 else "today" if d == 0 else f"in {d} day(s)"
                lines.append(f"- {i.name}: {when} ({i.expiration_date})")
            send_mail(
                subject=f"PantryPal: {len(lines)} item(s) need your attention",
                message="Use these up soon:\n\n" + "\n".join(lines),
                from_email=None,  # DEFAULT_FROM_EMAIL
                recipient_list=[user.email],
            )
            sent += 1
        self.stdout.write(self.style.SUCCESS(f"Sent {sent} alert email(s)."))
