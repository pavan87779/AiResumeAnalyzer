from django import forms
from .models import Resume


class ResumeUploadForm(forms.ModelForm):

    class Meta:

        model = Resume

        fields = ['title', 'resume_file']

        widgets = {

            'title': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'resume_file': forms.FileInput(attrs={
                'class': 'form-control'
            }),

        }


class JobDescriptionForm(forms.Form):

    job_description = forms.CharField(

        widget=forms.Textarea(attrs={

            'class': 'form-control',

            'rows': 10,

            'placeholder': 'Paste Job Description Here...'

        })

    )