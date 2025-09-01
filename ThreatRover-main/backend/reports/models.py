from django.db import models
from core.models import CustomUser

class IncidentReport(models.Model):
    created_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    summary = models.TextField()
    severity = models.CharField(max_length=10)

    def __str__(self):
        return f"Report by {self.created_by.username} on {self.created_at.strftime('%Y-%m-%d')}"