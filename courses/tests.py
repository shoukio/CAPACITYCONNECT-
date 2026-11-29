from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from courses.models import Course
from assessments.models import AnswerOption, Assessment, Question
from accounts.management.commands.seed_demo import (
    COURSE_SYLLABI,
    DEMO_ASSESSMENT_QUESTIONS,
    populate_course_syllabus,
    populate_default_assessment,
)


class CourseSyllabusTests(TestCase):
    def setUp(self):
        self.trainer = CustomUser.objects.create_user(
            username='syllabus-trainer',
            password='Training@123',
            role=CustomUser.Role.TRAINER,
            full_name='Demo Trainer',
        )
        self.employee = CustomUser.objects.create_user(
            username='syllabus-employee',
            password='Learning@123',
            role=CustomUser.Role.EMPLOYEE,
            full_name='Demo Learner',
        )
        self.course = Course.objects.create(
            title='Python for Business',
            description='Short description',
            category='Technical Skills',
            trainer=self.trainer,
            difficulty='Beginner',
            status=Course.Status.PUBLISHED,
        )

    def test_syllabus_is_substantive_and_safe_to_seed_repeatedly(self):
        syllabus = COURSE_SYLLABI[self.course.title]
        populate_course_syllabus(self.course, syllabus)
        populate_course_syllabus(self.course, syllabus)

        self.assertEqual(self.course.modules.count(), 3)
        self.assertEqual(sum(module.lessons.count() for module in self.course.modules.all()), 9)
        first_module = self.course.modules.first()
        self.assertIn('business rules', first_module.learning_objective)
        self.assertIn('Lesson focus:', first_module.lessons.first().content)

    def test_course_page_shows_lesson_content(self):
        populate_course_syllabus(self.course, COURSE_SYLLABI[self.course.title])
        self.client.force_login(self.employee)

        response = self.client.get(f'/courses/{self.course.pk}/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Your first business script')
        self.assertContains(response, 'Lesson focus:')
        self.assertContains(response, 'Before you begin')

    def test_new_demo_courses_have_complete_syllabi(self):
        new_course_titles = (
            'Excel for Business Reporting',
            'Financial Literacy for Teams',
            'Customer Service Excellence',
            'Inclusive Workplace Essentials',
        )
        for title in new_course_titles:
            with self.subTest(course=title):
                syllabus = COURSE_SYLLABI[title]
                course = Course.objects.create(
                    title=title,
                    description=syllabus['description'],
                    category='Professional Development',
                    trainer=self.trainer,
                    difficulty='Beginner',
                )
                populate_course_syllabus(course, syllabus)

                self.assertEqual(course.modules.count(), 3)
                self.assertEqual(sum(module.lessons.count() for module in course.modules.all()), 9)


class CourseAdminTests(TestCase):
    def setUp(self):
        admin = CustomUser.objects.create_superuser(
            username='course-admin',
            email='admin@example.com',
            password='AdminPassword@123',
        )
        self.trainer = CustomUser.objects.create_user(
            username='course-trainer',
            password='TrainerPassword@123',
            role=CustomUser.Role.TRAINER,
        )
        self.client.force_login(admin)

    def test_course_can_be_created_in_django_admin(self):
        response = self.client.post(
            reverse('admin:courses_course_add'),
            {
                'title': 'Admin Created Course',
                'description': 'A course created through Django admin.',
                'category': 'Professional Development',
                'difficulty': 'Beginner',
                'duration_hours': 3,
                'learning_objectives': 'Apply a new workplace skill.',
                'prerequisites': '',
                'status': Course.Status.PUBLISHED,
                'trainer': self.trainer.pk,
                'modules-TOTAL_FORMS': '0',
                'modules-INITIAL_FORMS': '0',
                'modules-MIN_NUM_FORMS': '0',
                'modules-MAX_NUM_FORMS': '1000',
            },
        )

        self.assertEqual(
            response.status_code,
            302,
            response.context['adminform'].form.errors if response.context else response.content.decode(),
        )
        course = Course.objects.get(title='Admin Created Course')
        self.assertEqual(course.status, Course.Status.PUBLISHED)


class DemoAssessmentTests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(
            title='Python for Business',
            description='Business-focused Python course.',
            category='Technical Skills',
            difficulty='Beginner',
        )

    def test_every_demo_course_has_topic_specific_assessment_content(self):
        self.assertEqual(set(COURSE_SYLLABI), set(DEMO_ASSESSMENT_QUESTIONS))

    def test_seeded_mcqs_match_course_topic_and_have_one_correct_option(self):
        populate_default_assessment(self.course)

        assessment = Assessment.objects.get(course=self.course)
        questions = list(assessment.questions.prefetch_related('options'))
        self.assertEqual(len(questions), 3)
        self.assertTrue(any('Python' in question.text or 'sales' in question.text for question in questions))
        for question in questions:
            with self.subTest(question=question.text):
                self.assertEqual(question.options.count(), 4)
                self.assertEqual(question.options.filter(is_correct=True).count(), 1)

    def test_seed_refreshes_only_unchanged_generic_placeholders(self):
        assessment = Assessment.objects.create(
            course=self.course,
            title=f'{self.course.title} Knowledge Check',
        )
        for order in range(1, 4):
            question = Question.objects.create(
                assessment=assessment,
                text=f'Which statement best describes a key principle in {self.course.title}?',
                order=order,
            )
            AnswerOption.objects.create(
                question=question,
                text='Apply learning through practical action',
                is_correct=True,
            )
            AnswerOption.objects.create(question=question, text='Ignore workplace context')
            AnswerOption.objects.create(question=question, text='Delay implementation')

        populate_default_assessment(self.course)
        self.assertNotContainsGenericPrompt(assessment)

        question = assessment.questions.first()
        question.text = 'Admin-authored question about Python'
        question.save(update_fields=['text'])
        populate_default_assessment(self.course)
        question.refresh_from_db()
        self.assertEqual(question.text, 'Admin-authored question about Python')

    def assertNotContainsGenericPrompt(self, assessment):
        self.assertFalse(
            assessment.questions.filter(
                text__startswith='Which statement best describes a key principle in '
            ).exists()
        )
