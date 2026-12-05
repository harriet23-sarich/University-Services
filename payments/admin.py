from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'student',
        'amount',
        'phone_number',
        'transaction_code',
        'status',
        'created_at',
    )

    list_filter = ('status', 'created_at')

    search_fields = (
        'student__registration_number',
        'transaction_code',
    )