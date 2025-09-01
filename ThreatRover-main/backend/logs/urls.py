from django.urls import path
from .views import (
    upload_log_view,
    upload_result_view,
    export_anomalies_csv,
    generate_report_view,
    export_anomalies_json,
    export_anomalies_pdf,
)

urlpatterns = [
    path('upload/', upload_log_view, name='upload_log'),
    path('result/', upload_result_view, name='upload_result'),
    path('generate-report/', generate_report_view, name='generate_report'),
    path('export/csv/<int:log_id>/', export_anomalies_csv, name='export_anomalies_csv'),
    path('export/json/<int:log_id>/', export_anomalies_json, name='export_anomalies_json'),
    path('export/pdf/<int:log_id>/', export_anomalies_pdf, name='export_anomalies_pdf'),
]