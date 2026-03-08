from django.db import models


class CopingMechanism(models.Model):
    category = models.CharField(max_length=100, db_index=True)
    label = models.CharField(max_length=255)
    duration_sec = models.PositiveIntegerField()
    animation = models.CharField(max_length=100, blank=True)
    text = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["category", "label"]
        indexes = [
            models.Index(fields=["category"]),
        ]

    def __str__(self):
        return f"{self.id} - {self.label}"