from django.urls import path
from . import views

urlpatterns = [
    path('', views.assessment_list, name='assessment_list'),
    path('create/', views.assessment_create, name='assessment_create'),
    path('<int:pk>/manage/', views.manage_assessment, name='manage_assessment'),
    path('<int:pk>/manage/questions/add/', views.edit_assessment_question, name='add_assessment_question'),
    path(
        '<int:pk>/manage/questions/<int:question_pk>/edit/',
        views.edit_assessment_question,
        name='edit_assessment_question',
    ),
    path(
        '<int:pk>/manage/questions/<int:question_pk>/delete/',
        views.delete_assessment_question,
        name='delete_assessment_question',
    ),
    path('<int:pk>/take/', views.take_assessment, name='take_assessment'),
    path('results/<int:pk>/', views.assessment_result, name='assessment_result'),
]
