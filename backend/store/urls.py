from django.urls import path

from . import views

urlpatterns = [
    path("payments/config/", views.payment_config, name="payment-config"),
    path("payments/paypal/create-order/", views.create_paypal_order, name="paypal-create-order"),
    path("payments/paypal/capture-order/", views.capture_paypal_order, name="paypal-capture-order"),
]
