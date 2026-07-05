from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Correo Electrónico", widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'ejemplo@correo.com'
    }))

    class Meta:
        model = User
        fields = ('username', 'email')
        labels = {
            'username': 'Nombre de usuario',
        }
        help_texts = {
            'username': 'Requerido. 150 caracteres o menos. Letras, dígitos y @/./+/-/_ solamente.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Apply CSS classes to fields for beautiful UI styling
        for field_name, field in self.fields.items():
            if field_name != 'email':  # Email class is already set above
                field.widget.attrs['class'] = 'form-control'
                field.widget.attrs['placeholder'] = f'Ingrese su {field.label.lower()}'
