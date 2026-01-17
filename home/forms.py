from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
import os
import csv

# Create your forms here.
here = os.path.dirname(__file__)

Grad_CHOICES= [
    ('Grad Student', 'Grad Student'),
    ('Undergrad Student', 'Undergrad Student'),
    ('Professional', 'Professional'),

    ]

class QuestionnaireForm(forms.Form):
    grad = forms.CharField(
        label='What type of student are you?',
        widget=forms.Select(
            choices=Grad_CHOICES,
            attrs={'class': 'form-select form-select-lg'}
        )
    )

class Question1UGForm(forms.Form):
    program_list = []
    with open(os.path.join(here,"Programs.csv"), encoding='utf-8') as csvDataFile:
        csvReader = csv.reader(csvDataFile)
        for row in csvReader:
            print(row[0])
            program_list.append([row[0],row[0]])
    program_list = sorted(program_list,key = lambda x: x[0])
    your_program = forms.CharField(
        label='What is your program?',
        widget=forms.Select(
            choices=program_list,
            attrs={'class': 'form-select form-select-lg'}
        )
    )


class Question2UGForm(forms.Form):
    your_major = forms.CharField(
        max_length=100,
        label='What is your major?',
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'e.g., Computer Science, Biology, Business Administration'
        })
    )

class Question3UGForm(forms.Form):
    your_minor = forms.CharField(
        max_length=100,
        required=False,
        label='What is your minor? (Optional)',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your minor or leave blank if none'
        })
    )


class Question4UGForm(forms.Form):
    YEAR_CHOICES = [
        ('1A', '1A'),
        ('1B', '2A'),
        ('1C', '1C'),
        ('2A', '2A'),
        ('2B', '2B'),
        ('3A', '3A'),
        ('3B', '3B'),
        ('4A', '4A'),
        ('4B', '4B'),
    ]
    your_year = forms.CharField(
        label='What year are you in?',
        widget=forms.Select(
            choices=YEAR_CHOICES,
            attrs={'class': 'form-select form-select-lg'}
        )
    )


class Question5UGForm(forms.Form):
    CREDIT_CHOICES = [
        ('0-30', '0-30 credits (Freshman)'),
        ('31-60', '31-60 credits (Sophomore)'),
        ('61-90', '61-90 credits (Junior)'),
        ('91-120', '91-120 credits (Senior)'),
        ('120+', '120+ credits (Senior+)'),
    ]
    your_credit = forms.CharField(
        label='How many credits have you completed?',
        widget=forms.Select(
            choices=CREDIT_CHOICES,
            attrs={'class': 'form-select form-select-lg'}
        )
    )


class Question1GForm(forms.Form):
    program_list = []
    with open(os.path.join(here, "GradePrograms.csv"), encoding='utf-8') as csvDataFile:
        csvReader = csv.reader(csvDataFile)
        for row in csvReader:
            print(row[0])
            program_list.append([row[0], row[0]])
    program_list = sorted(program_list, key=lambda x: x[0])
    your_program = forms.CharField(
        label='What is your graduate program?',
        widget=forms.Select(
            choices=program_list,
            attrs={'class': 'form-select form-select-lg'}
        )
    )


class Question2GForm(forms.Form):
    your_major = forms.CharField(
        max_length=100,
        label='What is your area of focus/specialization?',
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'e.g., Machine Learning, Organic Chemistry, Financial Analysis'
        })
    )


class Question3GForm(forms.Form):
    your_job = forms.CharField(
        max_length=100,
        required=False,
        label='Current or intended career path? (Optional)',
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'e.g., Research Scientist, Data Analyst, Professor'
        })
    )


class Question4GForm(forms.Form):
    YEAR_CHOICES = [
        ('1', 'Year 1'),
        ('2', 'Year 2'),
        ('3', 'Year 3'),
        ('4', 'Year 4'),
        ('5+', 'Year 5 or beyond'),
    ]
    your_year = forms.CharField(
        label='What year of graduate study are you in?',
        widget=forms.Select(
            choices=YEAR_CHOICES,
            attrs={'class': 'form-select form-select-lg'}
        )
    )


class NewUserForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super(NewUserForm, self).save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user
