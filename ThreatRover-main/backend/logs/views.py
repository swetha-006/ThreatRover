import os
import csv
import json
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import LogFile
from core.models import AuditLog
from mlengine.analyzer import detect_anomalies, generate_pdf_report

# 🔐 Role check
def is_analyst(user):
    return user.is_authenticated and user.role == 'analyst'

# 📁 Upload Log File
@login_required
@user_passes_test(is_analyst)
def upload_log_view(request):
    if request.method == "POST":
        uploaded_file = request.FILES.get("logfile")
        if not uploaded_file:
            messages.error(request, "No file uploaded.")
            return redirect("upload_log")

        ext = os.path.splitext(uploaded_file.name)[1].lower()
        if ext not in [".log", ".txt", ".csv"]:
            messages.error(request, "Unsupported file type.")
            return redirect("upload_log")

        # Save log file
        log_entry = LogFile.objects.create(file=uploaded_file, uploaded_by=request.user)

        # Run anomaly detection
        anomalies = detect_anomalies(log_entry.file.path)

        # Generate PDF report
        report_path = generate_pdf_report(uploaded_file.name, anomalies)

        # Update log entry
        log_entry.anomaly_count = len(anomalies)
        log_entry.report_file.name = report_path
        log_entry.save()

        from .utils import send_anomaly_report_email

# After saving log_entry and anomalies
        send_anomaly_report_email(request.user, uploaded_file.name, anomalies)

        # Log action
        AuditLog.objects.create(user=request.user, action=f"Uploaded log: {uploaded_file.name}")
        request.session["last_log_id"] = log_entry.id

        messages.success(request, f"File '{uploaded_file.name}' uploaded and analyzed.")
        return redirect("upload_result")

    return render(request, "upload_log.html")

# 📊 View Upload Result
@login_required
@user_passes_test(is_analyst)
def upload_result_view(request):
    log_id = request.session.get("last_log_id")
    log_entry = LogFile.objects.filter(id=log_id, uploaded_by=request.user).first()

    if not log_entry:
        messages.error(request, "No log file found or access denied.")
        return redirect("upload_log")

    anomalies = detect_anomalies(log_entry.file.path)

    # 🔍 Severity filter
    severity_filter = request.GET.get("severity")
    if severity_filter:
        anomalies = [a for a in anomalies if a.get("severity") == severity_filter]

    return render(request, "upload_result.html", {
        "filename": os.path.basename(log_entry.file.name),
        "anomalies": anomalies,
        "anomaly_count": len(anomalies),
        "report_path": log_entry.report_file.url if log_entry.report_file else "",
        "log_id": log_entry.id,
    })


# 🧾 Generate Report
@login_required
@user_passes_test(is_analyst)
def generate_report_view(request):
    logs = LogFile.objects.filter(uploaded_by=request.user).order_by('-uploaded_at')
    selected_log = None
    report_generated = False

    if request.method == "POST":
        log_id = request.POST.get("log_id")
        selected_log = LogFile.objects.filter(id=log_id, uploaded_by=request.user).first()

        if not selected_log:
            messages.error(request, "Invalid log selection.")
            return redirect("generate_report")

        # Run anomaly detection
        anomalies = detect_anomalies(selected_log.file.path)

        # Generate PDF report and get relative path
        report_path = generate_pdf_report(selected_log.file.name, anomalies)

        # Save report path to FileField
        selected_log.anomaly_count = len(anomalies)
        selected_log.report_file.name = report_path  # stores 'reports/filename.pdf'
        selected_log.save()
        
        # Log the action
        AuditLog.objects.create(user=request.user, action=f"Generated report for log: {selected_log.file.name}")
        messages.success(request, "Report generated successfully.")
        report_generated = True

    return render(request, "generate_report.html", {
        "logs": logs,
        "selected_log": selected_log,
        "report_generated": report_generated
    })
# 📤 Export Anomalies as CSV
@login_required
@user_passes_test(is_analyst)
def export_anomalies_csv(request, log_id):
    log = LogFile.objects.get(id=log_id, uploaded_by=request.user)
    anomalies = detect_anomalies(log.file.path)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{os.path.basename(log.file.name)}_anomalies.csv"'

    writer = csv.writer(response)
    writer.writerow(['Line Number', 'Line', 'Severity'])
    for a in anomalies:
        writer.writerow([a.get('line_num'), a.get('line'), a.get('severity')])
    return response

# 🧾 Export Anomalies as JSON
@login_required
@user_passes_test(is_analyst)
def export_anomalies_json(request, log_id):
    log = LogFile.objects.get(id=log_id, uploaded_by=request.user)
    anomalies = detect_anomalies(log.file.path)

    response = HttpResponse(json.dumps(anomalies, indent=2), content_type='application/json')
    response['Content-Disposition'] = f'attachment; filename="{os.path.basename(log.file.name)}_anomalies.json"'
    return response

from fpdf import FPDF
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import LogFile
from mlengine.analyzer import detect_anomalies
import os

@login_required
@user_passes_test(lambda u: u.is_authenticated and u.role == 'analyst')
def export_anomalies_pdf(request, log_id):
    try:
        log = LogFile.objects.get(id=log_id, uploaded_by=request.user)
        anomalies = detect_anomalies(log.file.path)

        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.set_font("Arial", size=12)

        pdf.cell(200, 10, txt=f"Anomaly Report for {os.path.basename(log.file.name)}", ln=True, align='C')
        pdf.ln(10)

        high_count = sum(1 for a in anomalies if a['severity'] == 'High')
        medium_count = sum(1 for a in anomalies if a['severity'] == 'Medium')
        pdf.multi_cell(0, 10, txt=f"Total anomalies: {len(anomalies)}\nHigh severity: {high_count}\nMedium severity: {medium_count}")
        pdf.ln(5)

        for anomaly in anomalies:
            line = f"Line {anomaly['line_num']}: {anomaly['line']} [Severity: {anomaly['severity']}]"
            pdf.multi_cell(0, 10, txt=line)
            pdf.ln(1)

        # ✅ Encode PDF as binary
        pdf_bytes = pdf.output(dest='S').encode('latin-1')

        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{os.path.basename(log.file.name)}_report.pdf"'
        return response

    except LogFile.DoesNotExist:
        return HttpResponse("Log file not found or access denied.", content_type="text/plain", status=404)

    except Exception as e:
        return HttpResponse(f"PDF generation failed: {str(e)}", content_type="text/plain", status=500)