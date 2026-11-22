from datetime import date

from django.conf import settings
from django.db import models


class PantryItem(models.Model):
    class Category(models.TextChoices):
        PRODUCE = "produce", "Produce"
        DAIRY = "dairy", "Dairy"
        MEAT = "meat", "Meat & Seafood"
        BAKERY = "bakery", "Bakery"
        PANTRY = "pantry", "Dry Goods"
        FROZEN = "frozen", "Frozen"
        BEVERAGE = "beverage", "Beverages"
        OTHER = "other", "Other"

    class Location(models.TextChoices):
        FRIDGE = "fridge", "Fridge"
        FREEZER = "freezer", "Freezer"
        SHELF = "shelf", "Pantry shelf"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pantry_items"
    )
    name = models.CharField(max_length=120)
    quantity = models.DecimalField(max_digits=8, decimal_places=2, default=1)
    unit = models.CharField(max_length=20, blank=True, default="")
    category = models.CharField(
        max_length=20, choices=Category.choices, default=Category.OTHER
    )
    location = models.CharField(
        max_length=20, choices=Location.choices, default=Location.SHELF
    )
    purchase_date = models.DateField(default=date.today)
    expiration_date = models.DateField(null=True, blank=True)
    notes = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["expiration_date", "name"]

    def __str__(self):
        return f"{self.name} ({self.owner})"

    @property
    def days_until_expiry(self):
        if self.expiration_date is None:
            return None
        return (self.expiration_date - date.today()).days

    @property
    def status(self):
        d = self.days_until_expiry
        if d is None:
            return "no_date"
        if d < 0:
            return "expired"
        if d <= 3:
            return "expiring_soon"
        return "fresh"


class ShoppingListItem(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shopping_items"
    )
    name = models.CharField(max_length=120)
    quantity = models.DecimalField(max_digits=8, decimal_places=2, default=1)
    unit = models.CharField(max_length=20, blank=True, default="")
    category = models.CharField(
        max_length=20, choices=PantryItem.Category.choices, default=PantryItem.Category.OTHER
    )
    checked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["checked", "name"]

    def __str__(self):
        return f"{self.name} ({self.owner})"
