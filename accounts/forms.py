from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import CustomUser


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class':'form-control','placeholder':'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control','placeholder':'Password'}))


class RegistrationForm(UserCreationForm):
    full_name = forms.CharField(max_length=150)
    email = forms.EmailField()

    class Meta:
        model = CustomUser
        fields = ('username','full_name','email','department','designation','password1','password2')

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class ProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('full_name','email','designation','department','phone','profile_photo')
        labels = {
            'full_name': 'Full name',
            'email': 'Email address',
            'designation': 'Job title',
            'department': 'Department',
            'phone': 'Phone number',
            'profile_photo': 'Profile photo',
        }
        widgets = {
            'full_name': forms.TextInput(attrs={'class':'form-control','placeholder':'Enter your full name'}),
            'email': forms.EmailInput(attrs={'class':'form-control','placeholder':'name@company.com'}),
            'designation': forms.TextInput(attrs={'class':'form-control','placeholder':'e.g. Learning Analyst'}),
            'department': forms.Select(attrs={'class':'form-control'}),
            'phone': forms.TextInput(attrs={'class':'form-control','placeholder':'e.g. +1 555 000 0000'}),
            'profile_photo': forms.ClearableFileInput(attrs={'class':'profile-photo-input','accept':'image/*'}),
        }
