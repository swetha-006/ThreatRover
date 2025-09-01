from django.db import models
from django.conf import settings

class LogFile(models.Model):
    file = models.FileField(upload_to='logs/', null=True, blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    anomaly_count = models.PositiveIntegerField(default=0)
    report_file = models.FileField(upload_to='reports/', null=True, blank=True)

    def __str__(self):
        return f"{self.file.name} ({self.uploaded_by.username})"