from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from decimal import Decimal, InvalidOperation

from student.models import Student
from .models import Payment
from .mpesa import initiate_stk_push

import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.db import transaction
from fees.models import Fee


@require_http_methods(["GET", "POST"])
def make_payment(request):

    if request.method == "POST":

        registration_number = request.POST.get(
            "registration_number", ""
        ).strip()

        phone_number = request.POST.get(
            "phone_number", ""
        ).strip()

        try:
            amount = Decimal(request.POST.get("amount", "0"))

            if not amount.is_finite() or amount <= 0:
                raise InvalidOperation

        except (InvalidOperation, ValueError):
            messages.error(request, "Please enter a valid payment amount.")
            return redirect("make_payment")

        # Find the student
        student = Student.objects.filter(
            registration_number=registration_number
        ).first()

        if not student:
            messages.error(
                request,
                "Student registration number was not found."
            )
            return redirect("make_payment")

        # Validate Kenyan M-Pesa phone number
        if phone_number.startswith("07") or phone_number.startswith("01"):
            phone_number = "254" + phone_number[1:]

        if not (
            phone_number.startswith("254")
            and len(phone_number) == 12
            and phone_number.isdigit()
        ):
            messages.error(
                request,
                "Enter a valid phone number, e.g. 2547XXXXXXXX."
            )
            return redirect("make_payment")

        # Create pending payment record
        payment = Payment.objects.create(
            student=student,
            amount=amount,
            phone_number=phone_number,
            status="PENDING"
        )

        try:
            response = initiate_stk_push(
                phone_number=phone_number,
                amount=amount,
                registration_number=registration_number
            )

            if response.get("ResponseCode") == "0":
                payment.checkout_request_id = response.get(
                    "CheckoutRequestID"
                )
                payment.save()

                messages.success(
                    request,
                    "STK Push sent! Check your phone and enter your M-Pesa PIN."
                )
            else:
                payment.status = "FAILED"
                payment.save()

                messages.error(
                    request,
                    response.get(
                        "ResponseDescription",
                        "Unable to initiate payment."
                    )
                )

        except Exception as error:
            payment.status = "FAILED"
            payment.save()

            print("M-Pesa error:", error)

            messages.error(
                request,
                "Unable to connect to M-Pesa. Please try again."
            )

        return redirect("make_payment")

    return render(request, "student/payment.html")


@csrf_exempt
@require_POST
def mpesa_callback(request):
    """Receive payment confirmation from Safaricom."""

    try:
        data = json.loads(request.body)
        callback = data["Body"]["stkCallback"]

        checkout_request_id = callback.get("CheckoutRequestID")
        result_code = int(callback.get("ResultCode", -1))

        with transaction.atomic():

            payment = Payment.objects.select_for_update().filter(
                checkout_request_id=checkout_request_id
            ).first()

            if payment is None:
                return JsonResponse({
                    "ResultCode": 0,
                    "ResultDesc": "Accepted"
                })

            # Prevent duplicate callback processing
            if payment.status != "PENDING":
                return JsonResponse({
                    "ResultCode": 0,
                    "ResultDesc": "Already processed"
                })

            if result_code == 0:

                items = callback.get(
                    "CallbackMetadata", {}
                ).get("Item", [])

                metadata = {
                    item["Name"]: item.get("Value")
                    for item in items
                }

                receipt_number = metadata.get("MpesaReceiptNumber")

                payment.transaction_code = receipt_number
                payment.status = "SUCCESS"
                payment.save()

                # Update the student's latest fee record
                fee = Fee.objects.select_for_update().filter(
                    student=payment.student
                ).order_by("-id").first()

                if fee:
                    fee.amount_paid += payment.amount
                    fee.save(update_fields=["amount_paid"])

            else:
                payment.status = "FAILED"
                payment.save(update_fields=["status"])

        return JsonResponse({
            "ResultCode": 0,
            "ResultDesc": "Accepted"
        })

    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        print("M-Pesa callback error:", error)

        return JsonResponse({
            "ResultCode": 1,
            "ResultDesc": "Callback processing error"
        }, status=400)

