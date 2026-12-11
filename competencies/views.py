from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import EmployeeCompetency
from courses.models import Course


@login_required
def competency_dashboard(request):
    records = EmployeeCompetency.objects.filter(employee=request.user).select_related('competency')
    gaps = [record for record in records if record.rating < record.target_rating]
    for record in records:
        record.gap_difference = max(record.target_rating - record.rating, 0)
    recommendations = []
    for gap in gaps:
        name = gap.competency.name.lower()
        recommendations.extend(Course.objects.filter(status='PUBLISHED').filter(
            title__icontains=name.split()[0]
        )[:2])
    recommendations = list(dict.fromkeys(recommendations))
    average_rating = (
        sum(record.rating for record in records) / len(records)
        if records
        else 0
    )
    strong_skills = sum(record.rating >= record.target_rating for record in records)
    return render(request, 'employee/competencies.html', {
        'records': records,
        'gaps': gaps,
        'recommendations': recommendations,
        'average_rating': average_rating,
        'strong_skills': strong_skills,
    })
