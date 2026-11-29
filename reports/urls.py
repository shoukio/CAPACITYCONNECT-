from django.urls import path
from . import views

urlpatterns = [
    path('', views.report_dashboard, name='reports'),
    path('export/csv/', views.export_enrollment_csv, name='export_training_csv'),
]
