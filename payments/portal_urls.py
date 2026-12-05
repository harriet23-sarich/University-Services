from django.urls import path
from .portal_views import make_payment, mpesa_callback

urlpatterns = [
    path("make-payment/", make_payment, name="make_payment"),
    path("mpesa/callback/", mpesa_callback, name="mpesa_callback"),
]