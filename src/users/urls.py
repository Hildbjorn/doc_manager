from django.contrib.auth import views as auth_views
from django.urls import path

from .views import (
    AllUsersView,
    CustomLoginView,
    CustomLogoutView,
    CustomPasswordResetView,
    DeleteAllInactiveUsersConfirmation,
    DeleteAllInactiveUsersView,
    LoginModalView,
    ProfileDeleteConfirmation,
    ProfileDeleteView,
    ProfileUpdateView,
    SignupModalView,
    SignUpView,
    SuperuserDeleteDenied,
    email_confirm_done,
    profile_activate,
)

urlpatterns = [
    # Регистрация и активация
    path('signup/', SignUpView.as_view(), name='profile_signup'),
    path('signup-modal/', SignupModalView.as_view(), name='profile_signup_modal'),
    path('email-confirm-done/', email_confirm_done, name='email_confirm_done'),
    path(
        'profile-activate/<uidb64>/<token>/',
        profile_activate,
        name='profile_activate',
    ),
    # Вход и выход
    path('login/', CustomLoginView.as_view(), name='profile_login'),
    path('login-modal/', LoginModalView.as_view(), name='profile_login_modal'),
    path('logout/', CustomLogoutView.as_view(), name='profile_logout'),
    # Восстановление пароля
    path(
        'password-reset/',
        CustomPasswordResetView.as_view(),
        name='password_reset',
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='registration/password_reset_done.html'
        ),
        name='password_reset_done',
    ),
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='registration/password_reset_confirm.html'
        ),
        name='password_reset_confirm',
    ),
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='registration/password_reset_complete.html'
        ),
        name='password_reset_complete',
    ),
    # Профиль
    path('profile/', ProfileUpdateView.as_view(), name='profile'),
    path(
        'profile-delete-confirmation/',
        ProfileDeleteConfirmation.as_view(),
        name='profile_delete_confirmation',
    ),
    path(
        'superuser-delete-denied/',
        SuperuserDeleteDenied.as_view(),
        name='superuser_delete_denied',
    ),
    path('profile-delete/', ProfileDeleteView.as_view(), name='profile_delete'),
    path(
        'delete-inactive-profiles/',
        DeleteAllInactiveUsersView.as_view(),
        name='delete_inactive_profiles',
    ),
    path(
        'delete-inactive-profiles/confirmation/',
        DeleteAllInactiveUsersConfirmation.as_view(),
        name='delete_inactive_profiles_confirmation',
    ),
    path('all-users/', AllUsersView.as_view(), name='all_users'),
]
