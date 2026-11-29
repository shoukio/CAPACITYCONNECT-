import json
import re

from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from courses.models import Course
from training.models import Enrollment


COURSE_STOP_WORDS = {
    'a', 'about', 'all', 'am', 'an', 'and', 'any', 'are', 'available', 'be',
    'but', 'can', 'could', 'course', 'courses', 'did', 'do', 'does', 'enroll',
    'enrollment', 'find', 'for', 'from', 'get', 'give', 'good', 'have', 'hello',
    'help', 'hey', 'hi', 'how', 'i', 'in', 'interested', 'is', 'it', 'its',
    'join', 'know', 'learn', 'learning', 'like', 'list', 'me', 'morning', 'my',
    'of', 'offer', 'on', 'our', 'please', 'recommend', 'recommendation',
    'recommendations', 'register', 'see', 'should', 'show', 'sign', 'some',
    'take', 'tell', 'the', 'there', 'they', 'this', 'to', 'training', 'up',
    'we', 'what', 'which', 'who', 'will', 'with', 'would', 'you', 'your',
    'want',
}


def _course_recommendations(query):
    terms = [
        word for word in re.findall(r'[a-z0-9]+', query.casefold())
        if len(word) > 1 and word not in COURSE_STOP_WORDS
    ]
    published = Course.objects.filter(status=Course.Status.PUBLISHED)
    if not terms:
        return list(published.order_by('title')[:3])

    fields = ('title', 'category', 'description', 'learning_objectives', 'prerequisites', 'difficulty')
    search = Q()
    for term in terms:
        for field in fields:
            search |= Q(**{f'{field}__icontains': term})

    courses = list(published.filter(search).distinct())

    def relevance(course):
        title = course.title.casefold()
        category = course.category.casefold()
        other_details = ' '.join((
            course.description,
            course.learning_objectives,
            course.prerequisites,
            course.difficulty,
        )).casefold()
        return sum(
            (3 if term in title else 0)
            + (2 if term in category else 0)
            + (1 if term in other_details else 0)
            for term in terms
        )

    return sorted(courses, key=lambda course: (-relevance(course), course.title))[:3]


def _has_word(words, *options):
    return any(option in words for option in options)


def landing(request):
    courses = Course.objects.filter(status='PUBLISHED')[:6]
    return render(request, 'landing.html', {'courses': courses})


@require_POST
def chatbot_message(request):
    try:
        payload = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'error': 'Please send a valid message.'}, status=400)

    if not isinstance(payload, dict):
        return JsonResponse({'error': 'Please send a valid message.'}, status=400)
    message = payload.get('message', '')
    if not isinstance(message, str) or not message.strip() or len(message) > 300:
        return JsonResponse({'error': 'Enter a message between 1 and 300 characters.'}, status=400)

    query = message.strip().casefold()
    words = set(re.findall(r'[a-z0-9]+', query))
    course_results = []

    if words and words.issubset({'hello', 'hi', 'hey', 'good', 'morning', 'afternoon', 'evening'}):
        answer = 'Hi! I can help you find courses and answer questions about enrollment, learning progress, assessments, and certificates. What would you like to know?'
    elif _has_word(words, 'enroll', 'enrollment', 'join', 'register') or {'sign', 'up'}.issubset(words):
        course_results = _course_recommendations(query)
        if request.user.is_authenticated:
            answer = 'Open Courses, choose a published course, then select “Enroll now” on its page. Your enrolled courses and progress are available from your dashboard.'
        else:
            answer = 'Sign in or create an account, open Courses, choose a published course, then select “Enroll now” on its page.'
        if course_results:
            answer += ' Here are published courses you can explore:'
    elif _has_word(words, 'assessment', 'assessments', 'quiz', 'quizzes', 'test', 'tests', 'score', 'scores'):
        answer = 'Open Assessments to see quizzes available to you. After you submit a quiz, your result page shows your score and whether you passed.'
    elif _has_word(words, 'certificate', 'certificates'):
        answer = 'A certificate is created when you complete all lessons in a course. Open Certificates to download certificates earned by your account.'
    elif _has_word(words, 'password', 'login', 'log', 'account', 'sign'):
        answer = 'Use Sign in to access your account. If you do not have an account, choose Get started; ask your administrator for help with role or access changes.'
    elif _has_word(words, 'progress', 'complete', 'completed', 'completion', 'lesson'):
        if request.user.is_authenticated and not (request.user.is_admin() or request.user.is_trainer()):
            enrollments = list(
                Enrollment.objects.filter(employee=request.user)
                .select_related('course')
                .order_by('-enrollment_date')[:3]
            )
            if enrollments:
                details = '; '.join(f'{item.course.title}: {item.progress}% complete' for item in enrollments)
                answer = f'Your course progress is {details}. Open a course to continue and mark each finished lesson complete.'
            else:
                answer = 'You are not enrolled in a course yet. Open Courses, choose a published course, and select “Enroll now” to get started.'
        else:
            answer = 'Open an enrolled course to continue. Mark each finished lesson complete; your dashboard shows the progress saved for your account.'
    elif _has_word(words, 'course', 'courses', 'learn', 'learning', 'training', 'skill', 'skills', 'recommend', 'recommendation', 'recommendations', 'catalog', 'workshop'):
        course_results = _course_recommendations(query)
        if course_results:
            answer = 'Here are published courses that best match your question:' if any(
                word not in COURSE_STOP_WORDS for word in words
            ) else 'Here are some published courses to explore:'
        elif Course.objects.filter(status=Course.Status.PUBLISHED).exists():
            answer = 'I could not find a published course matching those terms. Try another topic, or ask me to show available courses.'
        else:
            answer = 'There are no published courses yet. Check back soon or ask your administrator.'
    elif _has_word(words, 'hello', 'hi', 'hey'):
        answer = 'Hi! I can help you find courses and answer questions about enrollment, learning progress, assessments, and certificates. What would you like to know?'
    else:
        answer = 'I can help with finding courses, enrollment, learning progress, assessments, and certificates. Try asking about one of those topics.'

    return JsonResponse({
        'reply': answer,
        'courses': [
            {
                'title': course.title,
                'category': course.category,
                'url': f'/courses/{course.pk}/',
            }
            for course in course_results
        ],
    })
