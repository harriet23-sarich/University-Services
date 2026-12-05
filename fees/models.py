from django.db import models
from student.models import Student


class Fee(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="fees"
    )
    academic_year = models.CharField(max_length=20)
    semester = models.CharField(max_length=30)
    total_fees = models.DecimalField(max_digits=10, decimal_places=2)
    amount_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    @property
    def balance(self):
        return self.total_fees - self.amount_paid

    def __str__(self):
        return f"{self.student.registration_number} - {self.academic_year}"