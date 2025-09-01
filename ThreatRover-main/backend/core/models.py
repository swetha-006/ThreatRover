from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager

# 🔧 Custom User Manager
class CustomUserManager(BaseUserManager):
    def create_user(self, username, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')
        return self.create_user(username, email, password, **extra_fields)

# 👤 Custom User Model
class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('analyst', 'Analyst'),
        ('viewer', 'Viewer'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='viewer')
    objects = CustomUserManager()

    def __str__(self):
        return f"{self.username} ({self.role})"

# 📜 Audit Log
class AuditLog(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    action = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.action} at {self.timestamp.strftime('%Y-%m-%d %H:%M')}"

# ⚙️ System Settings
class SystemSettings(models.Model):
    alert_threshold = models.PositiveIntegerField(default=5)
    enable_notifications = models.BooleanField(default=True)
    default_role = models.CharField(
        max_length=20,
        choices=[('analyst', 'Analyst'), ('admin', 'Admin'), ('viewer', 'Viewer')],
        default='viewer'
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"System Settings (Last updated: {self.updated_at.strftime('%Y-%m-%d %H:%M')})"

    class Meta:
        verbose_name = "System Settings"
        verbose_name_plural = "System Settings"