from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from courses.models import Course, Lesson
from notifications.models import Notification
from .models import Enrollment, LessonProgress


@login_required
def enroll(request, pk):
    course = get_object_or_404(Course, pk=pk, status='PUBLISHED')
    enrollment, created = Enrollment.objects.get_or_create(employee=request.user, course=course)
    if created:
        Notification.objects.create(recipient=request.user, title='Enrollment confirmed', message=f'You enrolled in {course.title}.', link=f'/courses/{course.pk}/')
        messages.success(request, 'Enrollment confirmed.')
    else:
        messages.info(request, 'You are already enrolled.')
    return redirect('course_detail', pk=pk)


@login_required
def complete_lesson(request, enrollment_id, lesson_id):
    enrollment = get_object_or_404(Enrollment, pk=enrollment_id, employee=request.user)
    lesson = get_object_or_404(Lesson, pk=lesson_id, module__course=enrollment.course)
    LessonProgress.objects.update_or_create(enrollment=enrollment, lesson=lesson, defaults={'completed': True, 'completed_at': timezone.now()})
    total = Lesson.objects.filter(module__course=enrollment.course).count()
    completed = LessonProgress.objects.filter(enrollment=enrollment, completed=True).count()
    enrollment.progress = round(completed / max(total,1) * 100)
    if enrollment.progress >= 100:
        enrollment.status = 'COMPLETED'
        enrollment.completion_date = timezone.now()
    else:
        enrollment.status = 'IN_PROGRESS'
    enrollment.save()
    return redirect('course_detail', pk=enrollment.course_id)
