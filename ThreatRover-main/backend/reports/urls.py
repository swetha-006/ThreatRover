from django.urls import path
from .views import (
    viewer_summary_view,
    timeline_viewer_view,
    readonly_reports_view
)

urlpatterns = [
    path('viewer/summary/', viewer_summary_view, name='viewer_summary'),
    path('viewer/timeline/', timeline_viewer_view, name='timeline_viewer'),
    path('viewer/reports/', readonly_reports_view, name='readonly_reports'),
]