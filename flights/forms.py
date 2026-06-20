from django import forms
from .models import Flight

class FlightUploadForm(forms.ModelForm):
    class Meta:
        model = Flight
        fields = ['title', 'csv_file']