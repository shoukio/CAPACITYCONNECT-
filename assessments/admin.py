from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet

from .models import AnswerOption, Assessment, AssessmentAttempt, Question


class AnswerOptionInlineFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return

        options = [
            form.cleaned_data
            for form in self.forms
            if form.cleaned_data
            and not form.cleaned_data.get('DELETE')
            and form.cleaned_data.get('text')
        ]
        if len(options) < 2:
            raise ValidationError('Add at least two answer options.')
        if sum(bool(option.get('is_correct')) for option in options) != 1:
            raise ValidationError('Mark exactly one answer option as correct.')


class AnswerOptionInline(admin.TabularInline):
    model = AnswerOption
    formset = AnswerOptionInlineFormSet
    extra = 2


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'pass_percentage', 'is_published')
    list_filter = ('is_published', 'course')
    search_fields = ('title', 'course__title')


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'assessment', 'question_type', 'order')
    list_filter = ('assessment', 'question_type')
    search_fields = ('text', 'assessment__title', 'assessment__course__title')
    inlines = (AnswerOptionInline,)


@admin.register(AssessmentAttempt)
class AssessmentAttemptAdmin(admin.ModelAdmin):
    list_display = ('employee', 'assessment', 'passed', 'obtained_marks', 'total_marks', 'attempted_at')
    list_filter = ('passed', 'assessment')
    readonly_fields = ('employee', 'assessment', 'answers', 'total_marks', 'obtained_marks', 'passed', 'attempted_at')

