from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render
from django.db.models import Avg
from training.models import Enrollment
from assessments.models import AssessmentAttempt
from competencies.models import EmployeeCompetency
import csv
from django.db import models


@login_required
def report_dashboard(request):
    if not request.user.is_admin():
        return render(request, 'employee/recommendations.html', {'gaps': []})
    enrollments = Enrollment.objects.select_related('employee','course')
    attempts = AssessmentAttempt.objects.select_related('employee','assessment')
    gaps = EmployeeCompetency.objects.select_related('employee','competency').filter(rating__lt=models.F('target_rating'))
    context = {'enrollments': enrollments, 'attempts': attempts, 'gaps': gaps}
    return render(request, 'reports/dashboard.html', context)


@login_required
def export_enrollment_csv(request):
    if not request.user.is_admin():
        return HttpResponse('Forbidden', status=403)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="training-report.csv"'
    writer = csv.writer(response)
    writer.writerow(['Employee', 'Course', 'Status', 'Progress', 'Enrollment date'])
    for enrollment in Enrollment.objects.select_related('employee','course'):
        writer.writerow([
            enrollment.employee.full_name or enrollment.employee.username,
            enrollment.course.title,
            enrollment.status,
            enrollment.progress,
            enrollment.enrollment_date.date(),
        ])
    return response
