import uuid
from django.db import models
from django.conf import settings
from courses.models import Course


class Certificate(models.Model):
    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='certificates')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    certificate_id = models.CharField(max_length=36, unique=True, default=uuid.uuid4)
    completion_date = models.DateField(auto_now_add=True)
    authorized_name = models.CharField(max_length=150, default='Capacity Connect Training Directorate')
