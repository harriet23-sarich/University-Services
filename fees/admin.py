from django.contrib import admin
from .models import Fee


@admin.register(Fee)
class FeeAdmin(admin.ModelAdmin):
    list_display = (
        'student',
        'academic_year',
        'semester',
        'total_fees',
        'amount_paid',
        'balance',
    )

    search_fields = ('student__registration_number',)