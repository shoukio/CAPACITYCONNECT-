from django import forms
from .models import Course


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ('title','description','thumbnail','category','trainer','difficulty','duration_hours','learning_objectives','prerequisites','status')
        widgets = {name: forms.TextInput(attrs={'class':'form-control'}) for name in ('title','category','duration_hours')}
