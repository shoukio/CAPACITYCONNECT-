from django.urls import path
from . import views

urlpatterns = [
    path('', views.router, name='dashboard_router'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('trainer/', views.trainer_dashboard, name='trainer_dashboard'),
    path('employee/', views.employee_dashboard, name='employee_dashboard'),
]
