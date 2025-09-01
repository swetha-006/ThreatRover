from django.core.mail import send_mail
from django.template.loader import render_to_string

def send_anomaly_report_email(user, filename, anomalies):
    subject = f"Anomaly Report for {filename}"
    to_email = user.email

    context = {
        "username": user.get_full_name() or user.username,
        "filename": filename,
        "anomaly_count": len(anomalies),
        "high_count": sum(1 for a in anomalies if a['severity'] == 'High'),
        "medium_count": sum(1 for a in anomalies if a['severity'] == 'Medium'),
    }

    message = render_to_string("emails/anomaly_report.txt", context)

    send_mail(
        subject,
        message,
        None,
        [to_email],
        fail_silently=False,
    )