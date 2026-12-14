from django import forms
from .models import Partner
import re


class PartnerForm(forms.ModelForm):
    class Meta:
        model = Partner
        fields = ['name', 'partner_type', 'rating', 'address',
                  'director_name', 'phone', 'email']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'partner_type': forms.Select(attrs={'class': 'form-control'}),
            'rating': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'director_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def clean_rating(self):
        rating = self.cleaned_data.get('rating')
        if rating is None:
            raise forms.ValidationError('Рейтинг обязателен')
        try:
            rating = int(rating)
            if rating < 0:
                raise ValueError
        except (ValueError, TypeError):
            raise forms.ValidationError('Рейтинг должен быть целым неотрицательным числом')
        return rating

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '')
        if phone and not re.match(r'^[\d\+\-\(\)\s]+$', phone):
            raise forms.ValidationError('Телефон должен содержать только цифры, +, -, (, )')
        return phone

    def clean_email(self):
        email = self.cleaned_data.get('email', '')
        if email and ('@' not in email or '.' not in email.split('@')[-1]):
            raise forms.ValidationError('Введите корректный email (например, user@domain.com)')
        return email