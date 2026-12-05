
from django.shortcuts import render

from rest_framework import viewsets

from .models import Student
from .serializers import StudentSerializer

from fees.models import Fee
from payments.models import Payment


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer


def dashboard(request):

    registration_number = request.GET.get("registration_number")

    # Remember the student's registration number
    if registration_number:
        request.session["registration_number"] = registration_number

    else:
        registration_number = request.session.get("registration_number")

    student = None
    fee = None

    if registration_number:

        student = Student.objects.filter(
            registration_number=registration_number
        ).first()

        if student:
            fee = Fee.objects.filter(
                student=student
            ).order_by("-id").first()

    return render(
        request,
        "student/dashboard.html",
        {
            "student": student,
            "fee": fee,
        }
    )


def payment_history(request):

    registration_number = request.session.get("registration_number")

    student = None
    payments = Payment.objects.none()

    if registration_number:

        student = Student.objects.filter(
            registration_number=registration_number
        ).first()

        if student:
            payments = Payment.objects.filter(
                student=student
            ).order_by("-created_at")

    return render(
        request,
        "student/payment_history.html",
        {
            "student": student,
            "payments": payments,
        }
    )

