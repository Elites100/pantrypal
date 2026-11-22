from datetime import date, timedelta

import django_filters

from .models import PantryItem


class PantryItemFilter(django_filters.FilterSet):
    """
    Supports:
      ?category=dairy
      ?location=fridge
      ?expiring_within=7    -> items expiring in the next N days (not yet expired)
      ?expired=true         -> items already past their date
    """

    expiring_within = django_filters.NumberFilter(method="filter_expiring_within")
    expired = django_filters.BooleanFilter(method="filter_expired")

    class Meta:
        model = PantryItem
        fields = ["category", "location"]

    def filter_expiring_within(self, queryset, name, value):
        today = date.today()
        return queryset.filter(
            expiration_date__isnull=False,
            expiration_date__gte=today,
            expiration_date__lte=today + timedelta(days=int(value)),
        )

    def filter_expired(self, queryset, name, value):
        today = date.today()
        expired = queryset.filter(expiration_date__lt=today)
        return expired if value else queryset.exclude(pk__in=expired.values("pk"))
