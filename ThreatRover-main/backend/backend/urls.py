from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),        # Home, login, dashboard
    path('logs/', include('logs.urls')),   # Log uploads, timeline
    path('ml/', include('mlengine.urls')), # Anomaly detection
    path('reports/', include('reports.urls')), # PDF reports
]+ static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
