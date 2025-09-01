from django import forms
from .models import UploadedLog

class LogUploadForm(forms.ModelForm):
    class Meta:
        model = UploadedLog
        fields = ['file']
        labels = {
            'file': 'Select Log File',
        }
        widgets = {
            'file': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': '.log,.txt,.csv',
            }),
        }
        help_texts = {
            'file': 'Accepted formats: .log, .txt, .csv',
        }

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            ext = file.name.split('.')[-1].lower()
            if ext not in ['log', 'txt', 'csv']:
                raise forms.ValidationError("Unsupported file type. Please upload a .log, .txt, or .csv file.")
        return file