from datetime import date, timedelta

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import PantryItem, ShoppingListItem

User = get_user_model()


class AuthTests(APITestCase):
    def test_register_and_login(self):
        r = self.client.post(
            "/api/auth/register/",
            {"username": "ana", "email": "ana@x.com", "password": "s3cure-pass-99"},
        )
        self.assertEqual(r.status_code, 201)
        self.assertNotIn("password", r.data)
        r = self.client.post(
            "/api/auth/login/", {"username": "ana", "password": "s3cure-pass-99"}
        )
        self.assertEqual(r.status_code, 200)
        self.assertIn("access", r.data)

    def test_weak_password_rejected(self):
        r = self.client.post(
            "/api/auth/register/", {"username": "bob", "password": "12345678"}
        )
        self.assertEqual(r.status_code, 400)

    def test_pantry_requires_auth(self):
        self.assertEqual(self.client.get("/api/pantry/").status_code, 401)


class PantryTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("u1", password="pw-pw-pw-123")
        self.other = User.objects.create_user("u2", password="pw-pw-pw-123")
        self.client.force_authenticate(self.user)
        self.today = date.today()

    def _make(self, name, days, **kw):
        return PantryItem.objects.create(
            owner=self.user,
            name=name,
            expiration_date=self.today + timedelta(days=days) if days is not None else None,
            **kw,
        )

    def test_crud(self):
        r = self.client.post(
            "/api/pantry/",
            {"name": "Milk", "quantity": "1", "category": "dairy", "expiration_date": str(self.today + timedelta(days=5))},
        )
        self.assertEqual(r.status_code, 201)
        pk = r.data["id"]
        self.assertEqual(r.data["status"], "fresh")
        r = self.client.patch(f"/api/pantry/{pk}/", {"quantity": "2"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["quantity"], "2.00")
        self.assertEqual(self.client.delete(f"/api/pantry/{pk}/").status_code, 204)

    def test_users_are_isolated(self):
        PantryItem.objects.create(owner=self.other, name="Secret")
        item = self._make("Mine", 5)
        r = self.client.get("/api/pantry/")
        names = [i["name"] for i in r.data["results"]]
        self.assertEqual(names, ["Mine"])
        PantryItem.objects.get(name="Secret")
        other_pk = PantryItem.objects.get(name="Secret").pk
        self.assertEqual(self.client.get(f"/api/pantry/{other_pk}/").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/pantry/{other_pk}/").status_code, 404)
        self.assertTrue(PantryItem.objects.filter(pk=item.pk).exists())

    def test_expiry_before_purchase_rejected(self):
        r = self.client.post(
            "/api/pantry/",
            {
                "name": "Bad",
                "purchase_date": str(self.today),
                "expiration_date": str(self.today - timedelta(days=2)),
            },
        )
        self.assertEqual(r.status_code, 400)

    def test_status_labels(self):
        self.assertEqual(self._make("a", -1).status, "expired")
        self.assertEqual(self._make("b", 2).status, "expiring_soon")
        self.assertEqual(self._make("c", 10).status, "fresh")
        self.assertEqual(self._make("d", None).status, "no_date")

    def test_filters_and_search(self):
        self._make("Milk", 2, category="dairy")
        self._make("Rice", 300, category="pantry")
        self._make("Old yogurt", -3, category="dairy")
        r = self.client.get("/api/pantry/?expiring_within=7")
        self.assertEqual([i["name"] for i in r.data["results"]], ["Milk"])
        r = self.client.get("/api/pantry/?expired=true")
        self.assertEqual([i["name"] for i in r.data["results"]], ["Old yogurt"])
        r = self.client.get("/api/pantry/?category=dairy")
        self.assertEqual(len(r.data["results"]), 2)
        r = self.client.get("/api/pantry/?search=rice")
        self.assertEqual([i["name"] for i in r.data["results"]], ["Rice"])

    def test_expiring_endpoint_and_summary(self):
        self._make("Expired", -2)
        self._make("Soon", 1)
        self._make("Later", 30)
        r = self.client.get("/api/pantry/expiring/?days=7")
        self.assertEqual(sorted(i["name"] for i in r.data), ["Expired", "Soon"])
        s = self.client.get("/api/pantry/summary/").data
        self.assertEqual(s["total"], 3)
        self.assertEqual(s["expired"], 1)
        self.assertEqual(s["expiring_soon"], 1)
        self.assertEqual(s["fresh"], 1)


class ShoppingListTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("shopper", password="pw-pw-pw-123")
        self.client.force_authenticate(self.user)

    def test_move_checked_to_pantry(self):
        a = ShoppingListItem.objects.create(owner=self.user, name="Butter", checked=True)
        ShoppingListItem.objects.create(owner=self.user, name="Flour", checked=False)
        r = self.client.post("/api/shopping-list/move-checked/")
        self.assertEqual(r.data["moved"], 1)
        self.assertTrue(PantryItem.objects.filter(owner=self.user, name="Butter").exists())
        self.assertFalse(ShoppingListItem.objects.filter(pk=a.pk).exists())
        self.assertEqual(ShoppingListItem.objects.filter(owner=self.user).count(), 1)


class MealTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("cook", password="pw-pw-pw-123")
        self.client.force_authenticate(self.user)

    def test_suggestions_prefer_expiring_ingredients(self):
        t = date.today()
        PantryItem.objects.create(owner=self.user, name="Eggs", expiration_date=t + timedelta(days=1))
        PantryItem.objects.create(owner=self.user, name="Cheddar cheese", expiration_date=t + timedelta(days=30))
        PantryItem.objects.create(owner=self.user, name="Spinach", expiration_date=t + timedelta(days=1))
        r = self.client.get("/api/meals/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data[0]["title"], "Veggie Omelette")
        self.assertIn("eggs", r.data[0]["uses_expiring"])

    def test_expired_items_not_used(self):
        PantryItem.objects.create(
            owner=self.user, name="Eggs", expiration_date=date.today() - timedelta(days=2)
        )
        self.assertEqual(self.client.get("/api/meals/").data, [])
