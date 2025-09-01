from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .forms import RegisterForm, SettingsForm, AddUserForm
from .models import CustomUser, AuditLog, SystemSettings
from django.db import models

# 🔐 Role Checks
def is_admin(user):
    return user.is_authenticated and user.role == "admin"

def is_analyst(user):
    return user.is_authenticated and user.role == "analyst"

def is_viewer(user):
    return user.is_authenticated and user.role == "viewer"

# 🌐 Public Views
def home(request):
    return render(request, "home.html")

def login_view(request):
    if request.method == "POST":
        user = authenticate(request, username=request.POST.get("username"), password=request.POST.get("password"))
        if user:
            login(request, user)
            return redirect("dashboard")
        messages.error(request, "Invalid credentials.")
    return render(request, "login.html")

@login_required
def logout_view(request):
    logout(request)
    return redirect("login")

def register_view(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Registration successful. Please log in.")
        return redirect("login")
    return render(request, "register.html", {"form": form})

# 🧭 Dashboard Routing
@login_required
def dashboard(request):
    role = request.user.role
    if role == "admin":
        return redirect("admin_dashboard")
    elif role == "analyst":
        return redirect("analyst_dashboard")
    elif role == "viewer":
        return render(request, "dashboard_viewer.html")
    messages.error(request, "Unknown role.")
    return redirect("login")

# 📊 Admin Dashboard with Real-Time Metrics
from django.utils.timezone import now, timedelta

@login_required
@user_passes_test(is_admin)
def admin_dashboard_view(request):
    total_users = CustomUser.objects.count()
    audit_entries = AuditLog.objects.count()
    config_changes = AuditLog.objects.filter(action__icontains="config").count()
    recent_audit_logs = AuditLog.objects.order_by("-timestamp")[:5]

    # Simulated system health metrics
    system_uptime = "99.98%"  # Replace with actual uptime logic if available
    error_rate = 0.2          # Replace with actual error tracking
    last_config_sync = AuditLog.objects.filter(action__icontains="config").order_by("-timestamp").first().timestamp if config_changes else now() - timedelta(days=1)

    return render(request, "dashboard_admin.html", {
        "total_users": total_users,
        "audit_entries": audit_entries,
        "config_changes": config_changes,
        "recent_audit_logs": recent_audit_logs,
        "system_uptime": system_uptime,
        "error_rate": error_rate,
        "last_config_sync": last_config_sync,
    })

from logs.models import LogFile

@login_required
@user_passes_test(is_analyst)
def analyst_dashboard_view(request):
    logs_uploaded = LogFile.objects.filter(uploaded_by=request.user).count()
    anomalies_detected = LogFile.objects.filter(uploaded_by=request.user).aggregate(total=models.Sum("anomaly_count"))["total"] or 0
    active_threats = LogFile.objects.filter(uploaded_by=request.user, anomaly_count__gt=5).count()
    recent_logs = LogFile.objects.filter(uploaded_by=request.user).order_by("-uploaded_at")[:5]

    return render(request, "dashboard_analyst.html", {
        "logs_uploaded": logs_uploaded,
        "anomalies_detected": anomalies_detected,
        "active_threats": active_threats,
        "recent_logs": recent_logs,
    })

# 👥 Admin Views
@login_required
@user_passes_test(is_admin)
def manage_users_view(request):
    users = CustomUser.objects.all()
    return render(request, "manage_users.html", {"users": users})

@login_required
@user_passes_test(is_admin)
def delete_user_view(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    if user != request.user:
        user.delete()
        messages.success(request, "User deleted.")
    else:
        messages.error(request, "You cannot delete yourself.")
    return redirect("manage_users")

@login_required
@user_passes_test(is_admin)
def audit_logs_view(request):
    logs = AuditLog.objects.all().order_by("-timestamp")
    return render(request, "audit_logs.html", {"logs": logs})

@login_required
@user_passes_test(is_admin)
def system_settings_view(request):
    settings_obj = SystemSettings.objects.first()
    form = SettingsForm(request.POST or None, instance=settings_obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Settings updated.")
        return redirect("system_settings")
    return render(request, "system_settings.html", {"form": form})