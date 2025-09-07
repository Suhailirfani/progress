from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Student, Teacher, ClassRoom

class UserUploadForm(forms.Form):
    file = forms.FileField(label="Upload CSV/Excel")

