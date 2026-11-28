from django import forms
from .models import Inscription


class InscriptionForm(forms.ModelForm):

    class Meta:
        model = Inscription
        fields = ['nom', 'email']

        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Votre nom'
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Votre adresse e-mail'
            }),
        }