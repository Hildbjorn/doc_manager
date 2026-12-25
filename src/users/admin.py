from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from common.admin_utils import AdminImageMixin

from .forms import ProfileChangeForm, ProfileCreationForm
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(AdminImageMixin, UserAdmin):
    add_form = ProfileCreationForm
    form = ProfileChangeForm
    model = Profile

    image_field = 'image'
    default_image = 'img/no_photo.svg'

    def get_form(self, request, obj=None, **kwargs):
        form_class = super().get_form(request, obj, **kwargs)
        if obj is None:
            class FormWithRequest(form_class):
                def __init__(self, *args, **inner_kwargs):
                    inner_kwargs['request'] = request
                    super().__init__(*args, **inner_kwargs)

            return FormWithRequest
        return form_class

    list_display = (
        'image_tag',
        'nic_name',
        '__str__',
        'position',
        'company',
        'email',
        'phone',
        'subscribe',
        'is_staff',
        'is_active',
        'is_superuser',
    )
    list_display_links = ('__str__', 'nic_name', 'image_tag', 'email')
    list_filter = ('email', 'is_staff', 'is_active')
    fieldsets = (
        ('Учетная запись', {'fields': ('reg_number', 'email', 'password')}),
        (
            'Персональные данные',
            {
                'fields': (
                    'image_thumbnail',
                    'image',
                    'nic_name',
                    'last_name',
                    'first_name',
                    'middle_name',
                    'phone',
                )
            },
        ),
        ('Место работы', {'fields': ('company', 'position')}),
        (
            'Согласие на обработку персональных данных',
            {'fields': (('agreement', 'subscribe'),)},
        ),
        ('Активность', {'fields': (('date_joined', 'last_login'),)}),
        ('Группы', {'fields': ('groups',)}),
        (
            'Разрешения',
            {
                'fields': (
                    ('is_active', 'is_staff', 'is_superuser'),
                    'user_permissions',
                )
            },
        ),
    )
    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': (
                    'email',
                    'password1',
                    'password2',
                    'is_staff',
                    'is_active',
                ),
            },
        ),
    )

    search_fields = (
        'nic_name',
        'last_name',
        'first_name',
        'middle_name',
        'company',
        'email',
        'phone',
    )
    ordering = ('last_name', 'first_name', 'middle_name', 'email', 'nic_name')
    readonly_fields = ('reg_number', 'image_thumbnail')
