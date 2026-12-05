from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        'registration_number',
        'full_name',
        'email',
        'phone_number',
        'course',
    )

    search_fields = (
        'registration_number',
        'full_name',
        'email',
    )