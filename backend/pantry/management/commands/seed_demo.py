from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from pantry.models import PantryItem, ShoppingListItem


class Command(BaseCommand):
    help = "Create a demo user (demo / demopass123) with sample pantry data."

    def handle(self, *args, **options):
        User = get_user_model()
        user, created = User.objects.get_or_create(
            username="demo", defaults={"email": "demo@example.com"}
        )
        user.set_password("demopass123")
        user.save()

        PantryItem.objects.filter(owner=user).delete()
        ShoppingListItem.objects.filter(owner=user).delete()

        t = date.today()
        sample = [
            ("Milk", 1, "gal", "dairy", "fridge", -1),
            ("Spinach", 1, "bag", "produce", "fridge", 1),
            ("Eggs", 12, "", "dairy", "fridge", 2),
            ("Chicken breast", 2, "lb", "meat", "fridge", 3),
            ("Cheddar cheese", 1, "block", "dairy", "fridge", 9),
            ("Tomatoes", 4, "", "produce", "shelf", 4),
            ("Onion", 3, "", "produce", "shelf", 20),
            ("Garlic", 1, "head", "produce", "shelf", 25),
            ("Pasta", 2, "box", "pantry", "shelf", 300),
            ("Rice", 1, "bag", "pantry", "shelf", 365),
            ("Bread", 1, "loaf", "bakery", "shelf", 2),
            ("Frozen peas", 1, "bag", "frozen", "freezer", 120),
            ("Bananas", 5, "", "produce", "shelf", 2),
            ("Yogurt", 4, "cups", "dairy", "fridge", 6),
        ]
        for name, qty, unit, cat, loc, days in sample:
            PantryItem.objects.create(
                owner=user,
                name=name,
                quantity=qty,
                unit=unit,
                category=cat,
                location=loc,
                purchase_date=t - timedelta(days=5),
                expiration_date=t + timedelta(days=days),
            )
        for name, qty, unit, cat in [
            ("Olive oil", 1, "bottle", "pantry"),
            ("Butter", 1, "lb", "dairy"),
            ("Flour", 1, "bag", "pantry"),
        ]:
            ShoppingListItem.objects.create(
                owner=user, name=name, quantity=qty, unit=unit, category=cat
            )
        self.stdout.write(self.style.SUCCESS("Demo data ready. Login: demo / demopass123"))
