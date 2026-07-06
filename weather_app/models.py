from django.db import models


class SearchHistory(models.Model):
    """
    Stores a record of each successful weather search.
    Only the last 10 records are kept (trimmed in the view/service layer).
    """
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=10, blank=True, default="")
    temperature_celsius = models.FloatField()
    condition = models.CharField(max_length=100)
    searched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-searched_at"]
        verbose_name = "Search History"
        verbose_name_plural = "Search History"

    def __str__(self):
        return f"{self.city} ({self.temperature_celsius}°C) at {self.searched_at:%Y-%m-%d %H:%M}"
