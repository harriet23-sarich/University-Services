
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import StudentViewSet, dashboard, payment_history

router = DefaultRouter()
router.register('students', StudentViewSet)

urlpatterns = [
    # University dashboard
    path('', dashboard, name='dashboard'),

    # Payment history
    path('history/', payment_history, name='payment_history'),

    # Student API
    path('api/', include(router.urls)),
]

