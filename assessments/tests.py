from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from certificates.models import Certificate
from courses.models import Course, CourseModule, Lesson
from training.models import Enrollment
from .models import AnswerOption, Assessment, AssessmentAttempt, Question


class AssessmentCertificateTests(TestCase):
    def setUp(self):
        self.employee = CustomUser.objects.create_user(
            username='assessment-employee',
            password='Learning@123',
            role=CustomUser.Role.EMPLOYEE,
        )
        trainer = CustomUser.objects.create_user(
            username='assessment-trainer',
            password='Training@123',
            role=CustomUser.Role.TRAINER,
        )
        self.course = Course.objects.create(
            title='Workplace Safety',
            description='Safety course',
            category='Professional Development',
            trainer=trainer,
            difficulty='Beginner',
            status=Course.Status.PUBLISHED,
        )
        self.module = CourseModule.objects.create(course=self.course, title='Safety basics')
        self.lesson = Lesson.objects.create(module=self.module, title='Introduction')
        self.assessment = Assessment.objects.create(
            course=self.course,
            title='Safety knowledge check',
            pass_percentage=70,
        )
        self.question = Question.objects.create(
            assessment=self.assessment,
            text='What should you do first in an emergency?',
        )
        self.correct_option = AnswerOption.objects.create(
            question=self.question,
            text='Follow the emergency procedure',
            is_correct=True,
        )
        self.incorrect_option = AnswerOption.objects.create(
            question=self.question,
            text='Ignore the alarm',
        )
        self.enrollment = Enrollment.objects.create(
            employee=self.employee,
            course=self.course,
        )
        self.client.force_login(self.employee)

    def test_assessment_is_unavailable_until_course_is_completed(self):
        response = self.client.get(reverse('take_assessment', args=[self.assessment.pk]))

        self.assertEqual(response.status_code, 404)
        self.assertFalse(AssessmentAttempt.objects.exists())

    def test_unconfigured_assessment_cannot_create_a_passing_attempt(self):
        self.enrollment.status = Enrollment.Status.COMPLETED
        self.enrollment.progress = 100
        self.enrollment.save()
        self.assessment.questions.all().delete()
        self.assessment.pass_percentage = 0
        self.assessment.save(update_fields=['pass_percentage'])

        response = self.client.post(reverse('take_assessment', args=[self.assessment.pk]))

        self.assertRedirects(response, reverse('course_detail', args=[self.course.pk]))
        self.assertFalse(AssessmentAttempt.objects.exists())
        self.assertFalse(Certificate.objects.filter(employee=self.employee, course=self.course).exists())

    def test_assessment_is_listed_after_course_completion(self):
        response = self.client.get(reverse('assessment_list'))
        self.assertNotContains(response, self.assessment.title)

        self.enrollment.status = Enrollment.Status.COMPLETED
        self.enrollment.progress = 100
        self.enrollment.save()
        response = self.client.get(reverse('assessment_list'))

        self.assertContains(response, self.assessment.title)
        self.assertContains(response, reverse('take_assessment', args=[self.assessment.pk]))

    def test_passing_completed_course_assessment_issues_certificate(self):
        self.enrollment.status = Enrollment.Status.COMPLETED
        self.enrollment.progress = 100
        self.enrollment.save()

        response = self.client.post(
            reverse('take_assessment', args=[self.assessment.pk]),
            {f'question_{self.question.pk}': self.correct_option.pk},
        )

        attempt = AssessmentAttempt.objects.get()
        self.assertEqual(response.status_code, 302)
        self.assertTrue(attempt.passed)
        self.assertTrue(Certificate.objects.filter(employee=self.employee, course=self.course).exists())
        self.assertEqual(self.client.get(response.url).status_code, 200)

    def test_failing_assessment_does_not_issue_certificate(self):
        self.enrollment.status = Enrollment.Status.COMPLETED
        self.enrollment.progress = 100
        self.enrollment.save()

        response = self.client.post(
            reverse('take_assessment', args=[self.assessment.pk]),
            {f'question_{self.question.pk}': self.incorrect_option.pk},
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(AssessmentAttempt.objects.get().passed)
        self.assertFalse(Certificate.objects.filter(employee=self.employee, course=self.course).exists())
        self.assertEqual(self.client.get(response.url).status_code, 200)

    def test_rounding_score_does_not_lower_the_configured_pass_mark(self):
        self.enrollment.status = Enrollment.Status.COMPLETED
        self.enrollment.progress = 100
        self.enrollment.save()
        self.assessment.pass_percentage = 67
        self.assessment.save(update_fields=['pass_percentage'])
        second_question = Question.objects.create(
            assessment=self.assessment,
            text='Which option is safe?',
            order=2,
        )
        second_correct = AnswerOption.objects.create(
            question=second_question,
            text='Use the approved process',
            is_correct=True,
        )
        AnswerOption.objects.create(
            question=second_question,
            text='Skip the procedure',
        )
        third_question = Question.objects.create(
            assessment=self.assessment,
            text='What should happen next?',
            order=3,
        )
        AnswerOption.objects.create(
            question=third_question,
            text='Check the result',
            is_correct=True,
        )
        third_wrong = AnswerOption.objects.create(
            question=third_question,
            text='Ignore the result',
        )

        response = self.client.post(
            reverse('take_assessment', args=[self.assessment.pk]),
            {
                f'question_{self.question.pk}': self.correct_option.pk,
                f'question_{second_question.pk}': second_correct.pk,
                f'question_{third_question.pk}': third_wrong.pk,
            },
            follow=True,
        )

        attempt = AssessmentAttempt.objects.get()
        self.assertContains(response, '66.7%')
        self.assertEqual(attempt.obtained_marks, 2)
        self.assertEqual(attempt.total_marks, 3)
        self.assertFalse(attempt.passed)
        self.assertFalse(Certificate.objects.filter(employee=self.employee, course=self.course).exists())


class AssessmentAdminTests(TestCase):
    def setUp(self):
        admin = CustomUser.objects.create_superuser(
            username='assessment-admin',
            email='assessment-admin@example.com',
            password='AdminPassword@123',
        )
        self.course = Course.objects.create(
            title='Admin MCQ course',
            description='Course managed through admin',
            category='Training',
            difficulty='Beginner',
        )
        self.assessment = Assessment.objects.create(
            course=self.course,
            title='Admin knowledge check',
        )
        self.client.force_login(admin)

    def question_form_data(self, include_correct_answer=True, existing_options=None):
        data = {
            'assessment': self.assessment.pk,
            'text': 'What is the first step?',
            'question_type': 'MCQ',
            'marks': '1',
            'order': '1',
            'options-TOTAL_FORMS': '2',
            'options-INITIAL_FORMS': '2' if existing_options else '0',
            'options-MIN_NUM_FORMS': '0',
            'options-MAX_NUM_FORMS': '1000',
            'options-0-text': 'Check the requirements',
            'options-1-text': 'Skip validation',
        }
        if existing_options:
            data['options-0-id'] = existing_options[0].pk
            data['options-1-id'] = existing_options[1].pk
        if include_correct_answer:
            data['options-0-is_correct'] = 'on'
        return data

    def test_admin_can_add_and_edit_mcqs_and_their_options(self):
        add_url = reverse('admin:assessments_question_add')
        response = self.client.post(add_url, self.question_form_data())

        self.assertEqual(response.status_code, 302)
        question = Question.objects.get(assessment=self.assessment)
        self.assertEqual(question.options.filter(is_correct=True).count(), 1)

        options = list(question.options.order_by('pk'))
        change_data = self.question_form_data(existing_options=options)
        change_data['text'] = 'What should you confirm first?'
        change_data['options-0-text'] = 'Confirm the requirements'
        response = self.client.post(
            reverse('admin:assessments_question_change', args=[question.pk]),
            change_data,
        )

        self.assertEqual(response.status_code, 302)
        question.refresh_from_db()
        self.assertEqual(question.text, 'What should you confirm first?')
        self.assertTrue(question.options.filter(text='Confirm the requirements', is_correct=True).exists())

    def test_admin_cannot_save_mcq_without_a_correct_option(self):
        response = self.client.post(
            reverse('admin:assessments_question_add'),
            self.question_form_data(include_correct_answer=False),
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Question.objects.filter(assessment=self.assessment).exists())


class AssessmentManagementPageTests(TestCase):
    def setUp(self):
        self.admin = CustomUser.objects.create_superuser(
            username='assessment-manager',
            email='assessment-manager@example.com',
            password='AdminPassword@123',
        )
        self.course = Course.objects.create(
            title='Subject management course',
            description='Course managed in the learning portal',
            category='Training',
            difficulty='Beginner',
        )
        self.assessment = Assessment.objects.create(
            course=self.course,
            title='Subject knowledge check',
            is_published=False,
        )
        self.client.force_login(self.admin)

    def test_admin_can_create_assessment_for_a_course_subject(self):
        response = self.client.post(
            reverse('assessment_create'),
            {
                'course': self.course.pk,
                'title': 'New subject assessment',
                'description': 'Questions for the course subject.',
                'pass_percentage': 70,
                'time_limit_minutes': 30,
            },
        )

        assessment = Assessment.objects.get(title='New subject assessment')
        self.assertRedirects(response, reverse('manage_assessment', args=[assessment.pk]))
        self.assertFalse(assessment.is_published)

    def test_admin_can_manage_subject_and_create_edit_delete_mcqs(self):
        response = self.client.get(reverse('assessment_list'))
        self.assertContains(response, 'Edit subject &amp; MCQs')
        self.assertContains(response, self.assessment.title)

        manage_url = reverse('manage_assessment', args=[self.assessment.pk])
        response = self.client.post(
            manage_url,
            {
                'course': self.course.pk,
                'title': 'Updated course subject',
                'description': 'Updated subject details',
                'pass_percentage': 75,
                'time_limit_minutes': 20,
                'is_published': 'on',
            },
        )
        self.assertRedirects(response, manage_url)
        self.assessment.refresh_from_db()
        self.assertEqual(self.assessment.title, 'Updated course subject')
        self.assertTrue(self.assessment.is_published)

        add_url = reverse('add_assessment_question', args=[self.assessment.pk])
        response = self.client.post(
            add_url,
            {
                'text': 'Which action protects the account?',
                'question_type': 'MCQ',
                'marks': 2,
                'order': 1,
                'options-TOTAL_FORMS': 2,
                'options-INITIAL_FORMS': 0,
                'options-MIN_NUM_FORMS': 0,
                'options-MAX_NUM_FORMS': 1000,
                'options-0-text': 'Use multi-factor authentication',
                'options-0-is_correct': 'on',
                'options-1-text': 'Share a password',
            },
        )
        self.assertRedirects(response, manage_url)
        question = Question.objects.get(assessment=self.assessment)
        self.assertEqual(question.options.filter(is_correct=True).count(), 1)

        edit_url = reverse(
            'edit_assessment_question',
            args=[self.assessment.pk, question.pk],
        )
        response = self.client.get(edit_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Use multi-factor authentication')

        options = list(question.options.order_by('pk'))
        response = self.client.post(
            edit_url,
            {
                'text': 'Which account-security step is recommended?',
                'question_type': 'MCQ',
                'marks': 2,
                'order': 1,
                'options-TOTAL_FORMS': 4,
                'options-INITIAL_FORMS': 2,
                'options-MIN_NUM_FORMS': 0,
                'options-MAX_NUM_FORMS': 1000,
                'options-0-id': options[0].pk,
                'options-0-text': 'Enable multi-factor authentication',
                'options-0-is_correct': 'on',
                'options-1-id': options[1].pk,
                'options-1-text': 'Share a password with coworkers',
                'options-2-text': '',
                'options-3-text': '',
            },
        )
        self.assertRedirects(response, manage_url)
        question.refresh_from_db()
        self.assertEqual(question.text, 'Which account-security step is recommended?')
        self.assertTrue(
            question.options.filter(
                text='Enable multi-factor authentication',
                is_correct=True,
            ).exists()
        )

        response = self.client.post(
            reverse(
                'delete_assessment_question',
                args=[self.assessment.pk, question.pk],
            ),
        )
        self.assertRedirects(response, manage_url)
        self.assertFalse(Question.objects.filter(pk=question.pk).exists())

    def test_non_admin_cannot_manage_assessments_or_mcqs(self):
        employee = CustomUser.objects.create_user(
            username='assessment-page-employee',
            password='Learning@123',
            role=CustomUser.Role.EMPLOYEE,
        )
        self.client.force_login(employee)

        for url in (
            reverse('assessment_create'),
            reverse('manage_assessment', args=[self.assessment.pk]),
            reverse('add_assessment_question', args=[self.assessment.pk]),
        ):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 403)
