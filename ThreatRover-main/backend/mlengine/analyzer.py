import os
import re
from fpdf import FPDF
from django.conf import settings

import csv
import statistics

def detect_anomalies_csv(filepath):
    anomalies = []
    with open(filepath, 'r') as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    # Extract numeric fields
    bytes_sent = [int(row['Bytes_Sent']) for row in rows]
    duration = [int(row['Duration']) for row in rows]

    # Compute thresholds (e.g., z-score or IQR)
    avg_sent = statistics.mean(bytes_sent)
    std_sent = statistics.stdev(bytes_sent)

    for i, row in enumerate(rows):
        sent = int(row['Bytes_Sent'])
        dur = int(row['Duration'])

        # Example rule: unusually high traffic or short duration
        if sent > avg_sent + 2 * std_sent or dur < 5:
            anomalies.append({
                'line_num': i + 2,  # +2 for header and 0-index
                'line': str(row),
                'severity': 'High' if sent > avg_sent * 3 else 'Medium'
            })

    return anomalies

# 🔍 Rule-based anomaly detection
def detect_anomalies_text(filepath):
    anomalies = []
    with open(filepath, 'r') as f:
        for line_num, line in enumerate(f, start=1):
            if "ERROR" in line or "unauthorized" in line.lower():
                anomalies.append({
                    'line': line.strip(),
                    'line_num': line_num,
                    'severity': 'High' if 'ERROR' in line else 'Medium'
                })
    return anomalies

def detect_anomalies(filepath):
    if filepath.endswith('.csv'):
        return detect_anomalies_csv(filepath)
    else:
        return detect_anomalies_text(filepath)

# 📝 PDF report generator
def generate_pdf_report(filename, anomalies):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Anomaly Report for {filename}", ln=True, align='C')
    pdf.ln(10)

    for anomaly in anomalies:
        pdf.multi_cell(0, 10, txt=f"Line {anomaly['line_num']}: {anomaly['line']} [Severity: {anomaly['severity']}]")

    # ✅ Sanitize filename to avoid nested folders
    safe_name = re.sub(r'[\\/]', '_', filename)
    report_name = f"{safe_name}_report.pdf"

    # ✅ Ensure reports directory exists
    report_dir = os.path.join(settings.MEDIA_ROOT, "reports")
    os.makedirs(report_dir, exist_ok=True)

    # ✅ Save PDF to disk
    report_path = os.path.join(report_dir, report_name)
    pdf.output(report_path)

    # ✅ Return relative path for use in FileField or download link
    return f"reports/{report_name}"