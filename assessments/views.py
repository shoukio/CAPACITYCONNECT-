from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, redirect, render
from certificates.models import Certificate
from training.models import Enrollment
from .forms import AnswerOptionFormSet, AssessmentForm, QuestionForm
from .models import Assessment, AssessmentAttempt, Question


@login_required
def assessment_list(request):
    if request.user.is_admin():
        assessments = Assessment.objects.all()
    elif request.user.is_trainer():
        assessments = Assessment.objects.filter(is_published=True)
        assessments = assessments.filter(course__trainer=request.user)
    else:
        assessments = Assessment.objects.filter(
            is_published=True,
            course__enrollments__employee=request.user,
            course__enrollments__status=Enrollment.Status.COMPLETED,
        ).distinct()
    return render(request, 'assessments/list.html', {'assessments': assessments})


def _require_admin(request):
    if not request.user.is_admin():
        raise PermissionDenied


@login_required
def assessment_create(request):
    _require_admin(request)
    form = AssessmentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        assessment = form.save()
        messages.success(request, 'Assessment created. Add its MCQs before publishing it to learners.')
        return redirect('manage_assessment', pk=assessment.pk)
    return render(request, 'assessments/assessment_form.html', {'form': form})


@login_required
def manage_assessment(request, pk):
    _require_admin(request)
    assessment = get_object_or_404(Assessment, pk=pk)
    form = AssessmentForm(request.POST or None, instance=assessment)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Assessment details updated.')
        return redirect('manage_assessment', pk=assessment.pk)
    questions = assessment.questions.prefetch_related('options')
    return render(request, 'assessments/manage.html', {
        'assessment': assessment,
        'form': form,
        'questions': questions,
    })


@login_required
def edit_assessment_question(request, pk, question_pk=None):
    _require_admin(request)
    assessment = get_object_or_404(Assessment, pk=pk)
    if question_pk is None:
        question = Question(assessment=assessment)
    else:
        question = get_object_or_404(Question, pk=question_pk, assessment=assessment)

    question_form = QuestionForm(request.POST or None, instance=question)
    options_formset = AnswerOptionFormSet(
        request.POST or None,
        instance=question,
        prefix='options',
    )
    if request.method == 'POST' and question_form.is_valid() and options_formset.is_valid():
        with transaction.atomic():
            saved_question = question_form.save(commit=False)
            saved_question.assessment = assessment
            saved_question.save()
            options_formset.instance = saved_question
            options_formset.save()
        messages.success(request, 'MCQ saved.')
        return redirect('manage_assessment', pk=assessment.pk)

    return render(request, 'assessments/question_form.html', {
        'assessment': assessment,
        'question': question,
        'question_form': question_form,
        'options_formset': options_formset,
    })


@login_required
@require_POST
def delete_assessment_question(request, pk, question_pk):
    _require_admin(request)
    assessment = get_object_or_404(Assessment, pk=pk)
    question = get_object_or_404(Question, pk=question_pk, assessment=assessment)
    question.delete()
    messages.success(request, 'MCQ deleted.')
    return redirect('manage_assessment', pk=assessment.pk)


@login_required
def take_assessment(request, pk):
    assessment = get_object_or_404(Assessment, pk=pk, is_published=True)
    enrollment = get_object_or_404(
        Enrollment,
        employee=request.user,
        course=assessment.course,
        status=Enrollment.Status.COMPLETED,
    )
    if not 1 <= assessment.pass_percentage <= 100:
        messages.error(request, 'This assessment has an invalid pass mark. Please contact the course trainer.')
        return redirect('course_detail', pk=assessment.course_id)

    questions = list(assessment.questions.prefetch_related('options'))
    if not questions or any(
        question.marks <= 0
        or not any(option.is_correct for option in question.options.all())
        for question in questions
    ):
        messages.error(request, 'This assessment is not ready yet. Please contact the course trainer.')
        return redirect('course_detail', pk=assessment.course_id)

    if request.method == 'POST':
        obtained = 0
        total = sum(question.marks for question in questions)
        for question in questions:
            selected = request.POST.get(f'question_{question.pk}')
            correct = any(
                option.is_correct and str(option.pk) == selected
                for option in question.options.all()
            )
            if correct:
                obtained += question.marks
        percentage = obtained / total * 100
        passed = obtained * 100 >= assessment.pass_percentage * total
        attempt = AssessmentAttempt.objects.create(
            assessment=assessment, employee=request.user, answers=request.POST.dict(),
            total_marks=total, obtained_marks=obtained, passed=passed,
        )
        if passed:
            Certificate.objects.get_or_create(employee=request.user, course=assessment.course)
        messages.success(request, f'Result: {obtained}/{total} marks ({percentage:.1f}%).')
        return redirect('assessment_result', pk=attempt.pk)
    return render(request, 'assessments/take.html', {'assessment': assessment, 'enrollment': enrollment})


@login_required
def assessment_result(request, pk):
    attempt = get_object_or_404(AssessmentAttempt, pk=pk, employee=request.user)
    return render(request, 'assessments/result.html', {'attempt': attempt})
