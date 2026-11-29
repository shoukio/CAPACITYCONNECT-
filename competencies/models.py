from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Competency(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    skill_category = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class EmployeeCompetency(models.Model):
    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='competencies')
    competency = models.ForeignKey(Competency, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    target_rating = models.PositiveIntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(5)])
    assessment_date = models.DateField(auto_now=True)
    evaluator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='evaluated_competencies')

    class Meta:
        unique_together = ('employee', 'competency')
