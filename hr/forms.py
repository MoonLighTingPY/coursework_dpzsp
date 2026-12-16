from django import forms

from .models import Leave


class RequestForm(forms.ModelForm):
    class Meta:
        model = Leave
        fields = ['kind', 'start', 'end']
        widgets = {key: forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'})
                   for key in ('start', 'end')}