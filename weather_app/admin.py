from django.contrib import admin
from .models import SearchHistory


@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ("city", "country", "temperature_celsius", "condition", "searched_at")
    list_filter = ("condition",)
    search_fields = ("city",)
    ordering = ("-searched_at",)
