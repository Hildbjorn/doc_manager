from captcha.fields import CaptchaField, CaptchaTextInput
from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.forms import (
    AuthenticationForm,
    UserChangeForm,
    UserCreationForm,
)

from .models import Profile


class EmailNormalizationMixin:
    """Приводит e-mail к нижнему регистру и проверяет уникальность."""

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        if not email:
            return email

        queryset = Profile.objects.filter(email__iexact=email)
        if self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise forms.ValidationError(
                'Пользователь с таким e-mail уже зарегистрирован'
            )
        return email


class EmailAuthenticationForm(AuthenticationForm):
    """Форма входа, в которой поле username означает e-mail."""

    username = forms.EmailField(
        label='E-mail',
        widget=forms.EmailInput(
            attrs={
                'autofocus': True,
                'class': 'form-control floating',
                'placeholder': 'name@example.com',
                'autocomplete': 'email',
            }
        ),
    )

    def clean_username(self):
        return (self.cleaned_data.get('username') or '').strip().lower()


class ProfileCreationForm(EmailNormalizationMixin, UserCreationForm):
    email = forms.EmailField(
        label='E-mail',
        required=True,
        widget=forms.TextInput(
            attrs={
                'id': 'id_username',
                'class': 'form-control floating',
                'aria-describedby': 'emailHelp',
                'placeholder': 'name@example.com',
                'autocomplete': 'email',
            }
        ),
    )

    password1 = forms.CharField(
        label='Пароль',
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control floating',
                'autocomplete': 'new-password',
                'aria-describedby': 'password1Help',
            }
        ),
        help_text=password_validation.password_validators_help_text_html(),
    )

    password2 = forms.CharField(
        label='Пароль ещё раз',
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control floating',
                'autocomplete': 'new-password',
                'aria-describedby': 'password2Help',
            }
        ),
        strip=False,
        help_text='Введите тот же пароль, что ввели выше.',
    )

    captcha = CaptchaField(
        widget=CaptchaTextInput(
            attrs={
                'class': 'd-flex flex-row form-control',
                'placeholder': 'Введите решение уравнения',
            }
        )
    )

    is_staff = forms.BooleanField(
        required=False,
        label='В команде',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )
    is_active = forms.BooleanField(
        required=False,
        label='Активный',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

        if self.request and self.request.path.startswith('/admin/'):
            self.fields.pop('captcha', None)
        else:
            self.fields.pop('is_staff', None)
            self.fields.pop('is_active', None)

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
        return user

    class Meta:
        model = Profile
        fields = (
            'email',
            'password1',
            'password2',
            'is_staff',
            'is_active',
            'captcha',
        )


class ProfileChangeForm(EmailNormalizationMixin, UserChangeForm):
    """Форма изменения пользователя в админ-панели."""

    class Meta:
        model = Profile
        fields = ('email',)
        widgets = {
            'groups': forms.CheckboxSelectMultiple,
            'user_permissions': forms.CheckboxSelectMultiple,
        }


class ProfileUpdateForm(EmailNormalizationMixin, forms.ModelForm):
    """Форма обновления данных пользователя."""

    nic_name = forms.CharField(
        required=False,
        label='Псевдоним',
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'id': 'nic_name',
                'placeholder': 'Псевдоним',
            }
        ),
    )
    last_name = forms.CharField(
        required=False,
        label='Фамилия',
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'id': 'last_name',
                'placeholder': 'Фамилия',
            }
        ),
    )
    first_name = forms.CharField(
        required=False,
        label='Имя',
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'id': 'first_name',
                'placeholder': 'Имя',
            }
        ),
    )
    middle_name = forms.CharField(
        required=False,
        label='Отчество',
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'id': 'middle_name',
                'placeholder': 'Отчество',
            }
        ),
    )
    image = forms.ImageField(
        required=False,
        label='Аватар',
        widget=forms.FileInput(
            attrs={
                'class': 'form-control form-control-sm field_hidden',
                'id': 'image_field',
                'accept': '.jpg, .png, .gif',
                'type': 'file',
            }
        ),
    )
    phone = forms.CharField(
        required=False,
        label='Телефон',
        widget=forms.TextInput(
            attrs={
                'class': 'tel form-control',
                'id': 'phone',
                'placeholder': 'Телефон',
            }
        ),
    )
    email = forms.EmailField(
        label='E-mail',
        required=True,
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'id': 'email',
                'placeholder': 'user@mail.ru',
            }
        ),
        error_messages={
            'unique': 'Пользователь с таким e-mail уже зарегистрирован',
            'invalid': 'Введите корректное значение',
        },
    )
    company = forms.CharField(
        required=False,
        label='Компания',
        widget=forms.TextInput(
            attrs={
                'id': 'company',
                'name': 'company',
                'class': 'form-control company_field',
                'placeholder': 'Компания (введите название)',
                'autocomplete': 'off',
            }
        ),
    )
    position = forms.CharField(
        required=False,
        label='Должность',
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'id': 'position',
                'placeholder': 'Должность',
            }
        ),
    )
    agreement = forms.BooleanField(
        required=True,
        label='',
        widget=forms.CheckboxInput(
            attrs={
                'class': 'form-check-input',
                'type': 'checkbox',
                'role': 'switch',
                'id': 'agreement',
            }
        ),
    )
    subscribe = forms.BooleanField(
        required=False,
        label='',
        widget=forms.CheckboxInput(
            attrs={
                'class': 'form-check-input',
                'type': 'checkbox',
                'role': 'switch',
                'id': 'subscribe',
            }
        ),
    )

    class Meta:
        model = Profile
        fields = (
            'nic_name',
            'last_name',
            'first_name',
            'middle_name',
            'image',
            'phone',
            'email',
            'company',
            'position',
            'agreement',
            'subscribe',
        )

    def clean_nic_name(self):
        nic_name = (self.cleaned_data.get('nic_name') or '').strip().upper()
        if not nic_name:
            return nic_name

        queryset = Profile.objects.filter(nic_name__iexact=nic_name)
        if self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise forms.ValidationError(f"Ник '{nic_name}' уже существует.")
        return nic_name
