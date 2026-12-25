from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib.sites.shortcuts import get_current_site
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.template import loader
from django.urls import reverse, reverse_lazy
from django.utils.encoding import force_bytes, force_str
from django.utils.http import (
    url_has_allowed_host_and_scheme,
    urlsafe_base64_decode,
    urlsafe_base64_encode,
)
from django.views import View
from django.views.generic import (
    CreateView,
    FormView,
    ListView,
    TemplateView,
    UpdateView,
)

from common.utils import Communications

from .forms import EmailAuthenticationForm, ProfileCreationForm, ProfileUpdateForm
from .models import Profile
from .token import account_activation_token

__all__ = (
    'SignUpView',
    'SignupModalView',
    'CustomLoginView',
    'CustomPasswordResetView',
    'CustomLogoutView',
    'LoginModalView',
    'ProfileUpdateView',
    'ProfileDeleteConfirmation',
    'SuperuserDeleteDenied',
    'ProfileDeleteView',
    'AllUsersView',
    'DeleteAllInactiveUsersView',
    'profile_activate',
    'email_confirm_done',
)


def _activation_context(request, user):
    return {
        'protocol': 'https' if request.is_secure() else 'http',
        'domain': get_current_site(request).domain,
        'uid': urlsafe_base64_encode(force_bytes(user.pk)),
        'token': account_activation_token.make_token(user),
        'site_name': settings.SITE_NAME,
    }


def _send_activation_email(request, user):
    context = _activation_context(request, user)
    html_message = loader.render_to_string(
        'users/mail_layouts/email_confirm_mail.html',
        context,
    )
    Communications.send_email_to_user(
        subject='Подтверждение E-mail',
        message=html_message,
        html_message=html_message,
        email=user.email,
    )


class SignUpView(SuccessMessageMixin, CreateView):
    """Регистрация нового пользователя."""

    form_class = ProfileCreationForm
    template_name = 'registration/signup.html'

    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_active = False
        user.save()
        _send_activation_email(self.request, user)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('email_confirm_done')


class SignupModalView(SuccessMessageMixin, View):
    """Регистрация в модальном окне."""

    template_name = 'users/components/signup_modal.html'
    success_message = 'Регистрация прошла успешно. Проверьте вашу почту.'

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name, {'form': ProfileCreationForm()})

    def post(self, request, *args, **kwargs):
        form = ProfileCreationForm(request.POST)
        if not form.is_valid():
            return render(request, self.template_name, {'form': form})

        user = form.save(commit=False)
        user.is_active = False
        user.save()
        messages.success(request, self.success_message)
        _send_activation_email(request, user)
        return render(request, 'users/components/email_confirm_done_modal.html')


def email_confirm_done(request):
    """Страница «проверьте почту»."""
    return render(request, 'users/email_confirm_done.html')


def profile_activate(request, uidb64, token):
    """Активация пользователя по ссылке из письма."""
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = Profile.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, Profile.DoesNotExist):
        user = None

    if user is not None and account_activation_token.check_token(user, token):
        user.is_active = True
        user.save(update_fields=['is_active'])
        return render(request, 'users/email_confirm_complete.html')

    return render(request, 'users/email_confirm_denied.html')


class CustomPasswordResetView(FormView):
    """Сброс пароля с отправкой HTML-письма."""

    template_name = 'registration/password_reset_form.html'
    success_url = reverse_lazy('password_reset_done')
    form_class = PasswordResetForm

    def form_valid(self, form):
        email = form.cleaned_data['email']
        try:
            user = Profile.objects.get(email=email)
        except Profile.DoesNotExist:
            messages.success(
                self.request,
                'Если пользователь с таким e-mail существует, письмо будет отправлено.',
            )
            return super().form_valid(form)

        from django.contrib.auth.tokens import default_token_generator

        context = {
            'protocol': 'https' if self.request.is_secure() else 'http',
            'domain': self.request.get_host(),
            'uid': urlsafe_base64_encode(force_bytes(user.pk)),
            'token': default_token_generator.make_token(user),
            'user': user,
            'subject': 'Сброс пароля',
            'site_name': settings.SITE_NAME,
        }
        html_message = loader.render_to_string(
            'registration/password_reset_email.html',
            context,
        )
        Communications.send_email_to_user(
            subject=context['subject'],
            message=html_message,
            html_message=html_message,
            email=email,
        )
        messages.success(
            self.request,
            'Письмо с инструкциями по восстановлению пароля отправлено.',
        )
        return super().form_valid(form)


class ProfileUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    """Редактирование профиля пользователя."""

    model = Profile
    form_class = ProfileUpdateForm
    template_name = 'users/profile.html'
    success_message = 'Данные успешно обновлены.'

    def get_object(self, queryset=None):
        return get_object_or_404(Profile, pk=self.request.user.pk)

    def get_success_url(self):
        return reverse('profile')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.get_object()
        return context


class CustomLoginView(LoginView):
    """Вход с авторизацией по e-mail."""

    form_class = EmailAuthenticationForm
    template_name = 'registration/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        next_url = self.request.GET.get('next')
        if next_url and 'logout' in next_url:
            return self.get_redirect_url() or self.get_default_redirect_url()
        return super().get_success_url()


class LoginModalView(SuccessMessageMixin, View):
    """Вход в модальном окне."""

    template_name = 'users/components/login_modal.html'
    success_message = 'Вход в систему выполнен успешно.'

    def get(self, request, *args, **kwargs):
        storage = messages.get_messages(request)
        storage.used = True
        return render(request, self.template_name, {'form': EmailAuthenticationForm()})

    def post(self, request, *args, **kwargs):
        form = EmailAuthenticationForm(data=request.POST)
        if form.is_valid():
            storage = messages.get_messages(request)
            storage.used = True
            login(request, form.get_user())
            messages.success(request, self.success_message)

            next_url = request.POST.get('next')
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
            ):
                response = HttpResponse()
                response['HX-Redirect'] = next_url
                return response

            response = HttpResponse()
            response['HX-Redirect'] = reverse('profile')
            return response

        storage = messages.get_messages(request)
        storage.used = True
        messages.error(
            request,
            'Ошибка входа. Проверьте правильность e-mail и пароля.',
        )
        return render(request, self.template_name, {'form': form})


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('index')


class ProfileDeleteConfirmation(TemplateView):
    """Подтверждение удаления профиля."""

    def get_template_names(self, **kwargs):
        if self.request.user.is_authenticated and self.request.user.is_superuser:
            return ['users/components/superuser_delete_denied_modal.html']
        return ['users/components/profile_delete_confirmation.html']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile'] = get_object_or_404(Profile, pk=self.request.user.pk)
        return context

    def post(self, request, *args, **kwargs):
        profile = get_object_or_404(Profile, pk=request.user.pk)
        template_name = self.get_template_names()[0]
        return render(request, template_name, {'profile': profile})


class SuperuserDeleteDenied(TemplateView):
    template_name = 'users/components/superuser_delete_denied.html'


class ProfileDeleteView(SuccessMessageMixin, LoginRequiredMixin, View):
    model = Profile
    success_url = reverse_lazy('index')
    success_message = 'Профиль пользователя удалён'

    def delete_profile(self, request, *args, **kwargs):
        if request.user.is_superuser:
            return redirect('superuser_delete_denied')
        profile = get_object_or_404(Profile, pk=request.user.pk)
        profile.delete()
        messages.success(request, self.success_message)
        logout(request)
        return HttpResponseRedirect(self.success_url)

    def get(self, request, *args, **kwargs):
        return render(request, 'layout/access_denied.html')

    def post(self, request, *args, **kwargs):
        return self.delete_profile(request, *args, **kwargs)


class AllUsersView(UserPassesTestMixin, LoginRequiredMixin, ListView):
    """Список всех пользователей для суперпользователей."""

    model = Profile
    template_name = 'users/all_users.html'
    context_object_name = 'all_users'

    def test_func(self):
        return self.request.user.is_superuser


class DeleteAllInactiveUsersView(LoginRequiredMixin, View):
    """Удаление неактивных пользователей."""

    def post(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_superuser:
            inactive_users = Profile.objects.filter(is_active=False)
            if inactive_users.exists():
                inactive_users.delete()
                messages.success(request, 'Неактивные профили удалены.')
            else:
                messages.warning(request, 'В сервисе нет неактивных пользователей.')
        else:
            messages.error(request, 'У вас нет прав для выполнения этого действия.')
        return redirect('all_users')
