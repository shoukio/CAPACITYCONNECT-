import json

from django.test import TestCase

from accounts.models import CustomUser
from courses.models import Course
from training.models import Enrollment


class ChatbotMessageTests(TestCase):
    def setUp(self):
        Course.objects.create(
            title='Python Foundations',
            description='Learn practical Python.',
            category='Technical Skills',
            difficulty='Beginner',
            status='PUBLISHED',
        )
        Course.objects.create(
            title='Draft Python Workshop',
            description='Not yet available.',
            category='Technical Skills',
            difficulty='Beginner',
            status='DRAFT',
        )

    def test_course_recommendations_only_include_published_courses(self):
        response = self.client.post(
            '/chatbot/message/',
            data=json.dumps({'message': 'Recommend Python courses'}),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [course['title'] for course in response.json()['courses']],
            ['Python Foundations'],
        )

    def test_invalid_message_is_rejected(self):
        response = self.client.post(
            '/chatbot/message/',
            data=json.dumps({'message': ' '}),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 400)

    def test_enrollment_question_is_not_misclassified_as_course_recommendation(self):
        response = self.client.post(
            '/chatbot/message/',
            data=json.dumps({'message': 'How do I enroll in a course?'}),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('select “Enroll now”', response.json()['reply'])

    def test_unmatched_course_search_does_not_return_unrelated_courses(self):
        response = self.client.post(
            '/chatbot/message/',
            data=json.dumps({'message': 'Recommend a quantum cooking course'}),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['courses'], [])
        self.assertIn('could not find', response.json()['reply'])

    def test_course_search_handles_punctuation_and_excludes_drafts(self):
        response = self.client.post(
            '/chatbot/message/',
            data=json.dumps({'message': 'Recommend Python?'}),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [course['title'] for course in response.json()['courses']],
            ['Python Foundations'],
        )

    def test_broad_course_request_with_greeting_shows_available_courses(self):
        response = self.client.post(
            '/chatbot/message/',
            data=json.dumps({'message': 'Hi, can you recommend a course?'}),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [course['title'] for course in response.json()['courses']],
            ['Python Foundations'],
        )

    def test_progress_answer_uses_the_signed_in_employees_enrollments(self):
        employee = CustomUser.objects.create_user(
            username='chat-progress-employee',
            password='Learning@123',
            role=CustomUser.Role.EMPLOYEE,
        )
        Enrollment.objects.create(employee=employee, course=Course.objects.get(title='Python Foundations'), progress=40)
        self.client.force_login(employee)

        response = self.client.post(
            '/chatbot/message/',
            data=json.dumps({'message': 'How do I track my progress?'}),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('Python Foundations: 40% complete', response.json()['reply'])

    def test_quiz_and_certificate_questions_take_priority_over_lesson_completion(self):
        quiz_response = self.client.post(
            '/chatbot/message/',
            data=json.dumps({'message': 'How do I complete a quiz?'}),
            content_type='application/json',
        )
        certificate_response = self.client.post(
            '/chatbot/message/',
            data=json.dumps({'message': 'How do I complete lessons for a certificate?'}),
            content_type='application/json',
        )

        self.assertIn('Open Assessments', quiz_response.json()['reply'])
        self.assertIn('certificate is created', certificate_response.json()['reply'])
