from django.urls import path
from .views import anomaly_checker

urlpatterns = [
    path('check/', anomaly_checker, name='anomaly_checker'),
]