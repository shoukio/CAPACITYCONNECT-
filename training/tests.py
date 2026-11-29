from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from certificates.models import Certificate
from courses.models import Course, CourseModule, Lesson
from .models import Enrollment


class CourseCompletionTests(TestCase):
    def test_completing_course_does_not_issue_certificate_before_assessment(self):
        employee = CustomUser.objects.create_user(
            username='completion-employee',
            password='Learning@123',
            role=CustomUser.Role.EMPLOYEE,
        )
        trainer = CustomUser.objects.create_user(
            username='completion-trainer',
            password='Training@123',
            role=CustomUser.Role.TRAINER,
        )
        course = Course.objects.create(
            title='Course completion',
            description='A short course',
            category='Professional Development',
            trainer=trainer,
            difficulty='Beginner',
            status=Course.Status.PUBLISHED,
        )
        module = CourseModule.objects.create(course=course, title='Module')
        lesson = Lesson.objects.create(module=module, title='Lesson')
        enrollment = Enrollment.objects.create(employee=employee, course=course)
        self.client.force_login(employee)

        response = self.client.post(
            reverse('complete_lesson', args=[enrollment.pk, lesson.pk]),
        )

        enrollment.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(enrollment.status, Enrollment.Status.COMPLETED)
        self.assertFalse(Certificate.objects.filter(employee=employee, course=course).exists())
        detail_response = self.client.get(reverse('course_detail', args=[course.pk]))
        self.assertContains(detail_response, 'Course completed')
        self.assertContains(detail_response, 'lesson-completed')
        self.assertContains(detail_response, 'Completed')
