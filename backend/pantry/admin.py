from django.contrib import admin

from .models import PantryItem, ShoppingListItem


@admin.register(PantryItem)
class PantryItemAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "category", "location", "expiration_date")
    list_filter = ("category", "location")
    search_fields = ("name", "owner__username")


@admin.register(ShoppingListItem)
class ShoppingListItemAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "checked")
