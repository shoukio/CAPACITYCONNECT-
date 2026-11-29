from django import forms
from accounts.models import CustomUser


class EmployeeForm(forms.ModelForm):
    password = forms.CharField(required=False, widget=forms.PasswordInput(attrs={'class':'form-control'}))

    class Meta:
        model = CustomUser
        fields = ('username','full_name','email','department','designation','is_active','profile_photo')
        widgets = {name: forms.TextInput(attrs={'class':'form-control'}) for name in ('username','full_name','email','designation')}

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['department'].widget.attrs['class'] = 'form-control'
        self.fields['is_active'].widget.attrs['class'] = 'form-check-input'
        self.fields['profile_photo'].widget.attrs['class'] = 'form-control'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'EMPLOYEE'
        password = self.cleaned_data.get('password')
        if password:
            user.set_password(password)
        elif not user.pk:
            user.set_password('Capacity@123')
        if commit:
            user.save()
        return user
