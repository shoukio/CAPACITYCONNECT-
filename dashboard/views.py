from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.db.models import Avg, Count
from accounts.models import CustomUser, Department
from courses.models import Course
from training.models import Enrollment
from assessments.models import AssessmentAttempt


@login_required
def router(request):
    if request.user.is_admin():
        return redirect('admin_dashboard')
    if request.user.is_trainer():
        return redirect('trainer_dashboard')
    return redirect('employee_dashboard')


@login_required
def admin_dashboard(request):
    if not request.user.is_admin():
        return redirect('dashboard_router')
    employees = CustomUser.objects.filter(role='EMPLOYEE')
    context = {
        'total_employees': employees.count(),
        'active_trainers': CustomUser.objects.filter(role='TRAINER', is_active=True).count(),
        'total_courses': Course.objects.count(),
        'active_programs': Course.objects.filter(status='PUBLISHED').count(),
        'completion_rate': round(Enrollment.objects.filter(status='COMPLETED').count() / max(Enrollment.objects.count(),1) * 100),
        'avg_score': AssessmentAttempt.objects.aggregate(v=Avg('obtained_marks'))['v'] or 0,
        'departments': Department.objects.annotate(employee_count=Count('customuser')),
        'popular_courses': Course.objects.annotate(enrollment_count=Count('enrollments')).order_by('-enrollment_count')[:6],
    }
    return render(request, 'admin/dashboard.html', context)


@login_required
def trainer_dashboard(request):
    if not request.user.is_trainer():
        return redirect('dashboard_router')
    courses = Course.objects.filter(trainer=request.user)
    enrollments = Enrollment.objects.filter(course__in=courses)
    return render(request, 'trainer/dashboard.html', {'courses': courses, 'enrollments': enrollments})


@login_required
def employee_dashboard(request):
    enrollments = Enrollment.objects.filter(employee=request.user).select_related('course','course__trainer')
    return render(request, 'employee/dashboard.html', {'enrollments': enrollments})
