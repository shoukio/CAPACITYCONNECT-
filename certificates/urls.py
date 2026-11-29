from django.urls import path
from . import views

urlpatterns = [
    path('', views.certificate_list, name='certificate_list'),
    path('<int:pk>/pdf/', views.certificate_pdf, name='certificate_pdf'),
]
