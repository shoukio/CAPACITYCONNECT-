from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from .models import Course
from .forms import CourseForm
from training.models import Enrollment, LessonProgress
from certificates.models import Certificate


@login_required
def course_list(request):
    if request.user.is_admin():
        courses = Course.objects.all()
    elif request.user.is_trainer():
        courses = Course.objects.filter(trainer=request.user)
    else:
        courses = Course.objects.filter(status='PUBLISHED')
    return render(request, 'courses/list.html', {'courses': courses})


@login_required
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if not request.user.is_admin() and not request.user.is_trainer() and course.status != 'PUBLISHED':
        return redirect('course_list')
    enrollment = Enrollment.objects.filter(employee=request.user, course=course).first()
    certificate = Certificate.objects.filter(employee=request.user, course=course).first()
    assessments = course.assessments.filter(is_published=True)
    completed_lesson_ids = []
    if enrollment:
        completed_lesson_ids = list(
            LessonProgress.objects.filter(enrollment=enrollment, completed=True)
            .values_list('lesson_id', flat=True)
        )
    return render(request, 'courses/detail.html', {
        'course': course,
        'enrollment': enrollment,
        'certificate': certificate,
        'assessments': assessments,
        'completed_lesson_ids': completed_lesson_ids,
    })


@login_required
def course_create(request):
    if not (request.user.is_admin() or request.user.is_trainer()):
        return redirect('course_list')
    form = CourseForm(request.POST or None, request.FILES or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        course = form.save(commit=False)
        if request.user.is_trainer():
            course.trainer = request.user
        course.save()
        messages.success(request, 'Course created.')
        return redirect('course_detail', pk=course.pk)
    return render(request, 'courses/form.html', {'form': form})


@login_required
def course_edit(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if not request.user.is_admin() and course.trainer != request.user:
        return redirect('course_detail', pk=pk)
    form = CourseForm(request.POST or None, request.FILES or None, instance=course, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Course updated.')
        return redirect('course_detail', pk=pk)
    return render(request, 'courses/form.html', {'form': form, 'course': course})
