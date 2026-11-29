from django.urls import path
from . import views

urlpatterns = [
    path('courses/<int:pk>/enroll/', views.enroll, name='enroll'),
    path('<int:enrollment_id>/lessons/<int:lesson_id>/complete/', views.complete_lesson, name='complete_lesson'),
]
