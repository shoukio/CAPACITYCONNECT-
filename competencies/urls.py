from django.urls import path
from . import views

urlpatterns = [
    path('', views.competency_dashboard, name='competencies'),
]
