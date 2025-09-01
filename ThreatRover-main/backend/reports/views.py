from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from logs.models import LogFile
from core.models import AuditLog

def is_viewer(user):
    return user.is_authenticated and user.role == 'viewer'

# 📊 Viewer: Summary Dashboard
@login_required
@user_passes_test(is_viewer)
def viewer_summary_view(request):
    logs = LogFile.objects.filter(anomaly_count__gt=0).order_by('-uploaded_at')[:10]
    return render(request, "viewer_summary.html", {"logs": logs})

# 📜 Viewer: Timeline View
@login_required
@user_passes_test(is_viewer)
def timeline_viewer_view(request):
    logs = LogFile.objects.all().order_by('-uploaded_at')
    return render(request, "timeline_viewer.html", {"logs": logs})

# 📄 Viewer: Read-Only Reports
@login_required
@user_passes_test(is_viewer)
def readonly_reports_view(request):
    logs = LogFile.objects.exclude(report_file="").order_by('-uploaded_at')
    AuditLog.objects.create(user=request.user, action="Viewed read-only reports")
    return render(request, "readonly_reports.html", {"logs": logs})