from django.urls import path
from .views import (
    home, login_view, logout_view, register_view,
    dashboard,
    manage_users_view, delete_user_view,
    audit_logs_view, system_settings_view,
    admin_dashboard_view,
    analyst_dashboard_view,

)

urlpatterns = [
    path('', home, name='home'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/', register_view, name='register'),
    path('dashboard/', dashboard, name='dashboard'),
    path('platform/dashboard/', admin_dashboard_view, name='admin_dashboard'),
    path('dashboard/analyst/', analyst_dashboard_view, name='analyst_dashboard'),

    # Admin routes
    path('manage-users/', manage_users_view, name='manage_users'),
    path('delete-user/<int:user_id>/', delete_user_view, name='delete_user'),
    path('audit-logs/', audit_logs_view, name='audit_logs'),
    path('system-settings/', system_settings_view, name='system_settings'),
]