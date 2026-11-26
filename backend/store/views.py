"""Payment API views (PayPal + card via PayPal Buttons).

Flow:
1. Frontend GETs  /api/payments/config/            -> public client id + currency
2. Frontend POSTs /api/payments/paypal/create-order/  {items, currency}
   -> we create a local Order (PENDING), create a PayPal order, return its id
3. Buyer approves in the PayPal popup (PayPal balance OR debit/credit card)
4. Frontend POSTs /api/payments/paypal/capture-order/ {paypalOrderId}
   -> we capture with PayPal, verify the amount, mark the Order PAID

NOTE: item prices currently come from the request because there is no Product
model yet. When a catalogue exists, prices MUST be read from the database
server-side instead of trusting the client.
"""

from decimal import Decimal, InvalidOperation

from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status as http_status

from . import paypal_client
from .models import Order


@api_view(["GET"])
def payment_config(request):
    return Response(
        {
            "clientId": settings.PAYPAL_CLIENT_ID,
            "currency": getattr(settings, "PAYPAL_CURRENCY", "USD"),
            "mode": getattr(settings, "PAYPAL_MODE", "sandbox"),
        }
    )


def _order_total(items):
    total = Decimal("0")
    for item in items:
        price = Decimal(str(item["price"]))
        qty = int(item.get("quantity", 1))
        total += price * qty
    return total.quantize(Decimal("0.01"))


@api_view(["POST"])
def create_paypal_order(request):
    items = request.data.get("items") or []
    currency = request.data.get("currency") or getattr(
        settings, "PAYPAL_CURRENCY", "USD"
    )
    if not items:
        return Response(
            {"detail": "items is required"}, status=http_status.HTTP_400_BAD_REQUEST
        )
    try:
        total = _order_total(items)
    except (InvalidOperation, ValueError, KeyError, TypeError):
        return Response(
            {"detail": "invalid items"}, status=http_status.HTTP_400_BAD_REQUEST
        )

    order = Order.objects.create(items=items, total=total, currency=currency)
    try:
        paypal_order = paypal_client.create_order(total, currency)
    except Exception:
        order.status = Order.Status.FAILED
        order.save(update_fields=["status"])
        return Response(
            {"detail": "PayPal order creation failed - check PAYPAL_CLIENT_ID / PAYPAL_CLIENT_SECRET in backend/.env"},
            status=http_status.HTTP_502_BAD_GATEWAY,
        )
    order.paypal_order_id = paypal_order["id"]
    order.save(update_fields=["paypal_order_id"])
    return Response({"id": paypal_order["id"], "orderId": order.pk})


@api_view(["POST"])
def capture_paypal_order(request):
    paypal_order_id = request.data.get("paypalOrderId")
    if not paypal_order_id:
        return Response(
            {"detail": "paypalOrderId is required"},
            status=http_status.HTTP_400_BAD_REQUEST,
        )
    try:
        order = Order.objects.get(paypal_order_id=paypal_order_id)
    except Order.DoesNotExist:
        return Response(
            {"detail": "unknown order"}, status=http_status.HTTP_404_NOT_FOUND
        )
    if order.status == Order.Status.PAID:
        return Response({"status": "paid", "orderId": order.pk})

    try:
        result = paypal_client.capture_order(paypal_order_id)
    except Exception:
        return Response(
            {"detail": "PayPal capture failed"},
            status=http_status.HTTP_502_BAD_GATEWAY,
        )

    captured_value = None
    try:
        captured_value = Decimal(
            result["purchase_units"][0]["payments"]["captures"][0]["amount"]["value"]
        )
    except (KeyError, IndexError, TypeError, InvalidOperation):
        pass

    if result.get("status") == "COMPLETED" and captured_value == order.total:
        order.status = Order.Status.PAID
        order.payer_email = (result.get("payer") or {}).get("email_address", "")
        order.save(update_fields=["status", "payer_email"])
        return Response({"status": "paid", "orderId": order.pk})

    order.status = Order.Status.FAILED
    order.save(update_fields=["status"])
    return Response(
        {"detail": "capture did not complete or amount mismatch"},
        status=http_status.HTTP_400_BAD_REQUEST,
    )
