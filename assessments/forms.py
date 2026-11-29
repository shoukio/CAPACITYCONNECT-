from django import forms
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet, inlineformset_factory

from courses.models import Course
from .models import AnswerOption, Assessment, Question


class AssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = (
            'course',
            'title',
            'description',
            'pass_percentage',
            'time_limit_minutes',
            'is_published',
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['course'].queryset = Course.objects.order_by('title')
        self.fields['course'].label = 'Course subject'


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ('text', 'question_type', 'marks', 'order')


class AnswerOptionFormSet(BaseInlineFormSet):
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


AnswerOptionFormSet = inlineformset_factory(
    Question,
    AnswerOption,
    fields=('text', 'is_correct'),
    formset=AnswerOptionFormSet,
    extra=2,
    can_delete=True,
)
