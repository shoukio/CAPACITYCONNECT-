from django import forms
from .models import Course


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ('title','description','thumbnail','category','trainer','difficulty','duration_hours','learning_objectives','prerequisites','status')
        labels = {
            'title': 'Course title',
            'description': 'Description',
            'thumbnail': 'Cover image',
            'category': 'Category',
            'trainer': 'Assigned trainer',
            'difficulty': 'Difficulty level',
            'duration_hours': 'Duration',
            'learning_objectives': 'Learning objectives',
            'prerequisites': 'Prerequisites',
            'status': 'Course status',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Leadership Essentials'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Describe what learners will gain from this course'}),
            'thumbnail': forms.ClearableFileInput(attrs={'class': 'course-file-input', 'accept': 'image/*'}),
            'category': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Management'}),
            'trainer': forms.Select(attrs={'class': 'form-control'}),
            'difficulty': forms.Select(attrs={'class': 'form-control'}),
            'duration_hours': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'learning_objectives': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'List the skills and knowledge learners should acquire'}),
            'prerequisites': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Add any required experience or courses'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None and not user.is_admin():
            self.fields.pop('trainer', None)
