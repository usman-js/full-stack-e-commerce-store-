"""Minimal PayPal REST (Orders v2) client.

Docs: https://developer.paypal.com/docs/api/orders/v2/
Credentials come from backend/.env: PAYPAL_CLIENT_ID, PAYPAL_CLIENT_SECRET,
PAYPAL_MODE ("sandbox" for testing, "live" for real money).
"""

import requests
from django.conf import settings

BASE_URL = (
    "https://api-m.paypal.com"
    if getattr(settings, "PAYPAL_MODE", "sandbox") == "live"
    else "https://api-m.sandbox.paypal.com"
)


def _access_token():
    resp = requests.post(
        f"{BASE_URL}/v1/oauth2/token",
        data={"grant_type": "client_credentials"},
        auth=(settings.PAYPAL_CLIENT_ID, settings.PAYPAL_CLIENT_SECRET),
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def _headers():
    return {
        "Authorization": f"Bearer {_access_token()}",
        "Content-Type": "application/json",
    }


def create_order(total, currency="USD"):
    """Create a PayPal order for an exact amount. Returns PayPal's order dict."""
    resp = requests.post(
        f"{BASE_URL}/v2/checkout/orders",
        json={
            "intent": "CAPTURE",
            "purchase_units": [
                {"amount": {"currency_code": currency, "value": f"{total:.2f}"}}
            ],
        },
        headers=_headers(),
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def capture_order(paypal_order_id):
    """Capture (finalise) an approved PayPal order. Returns PayPal's order dict."""
    resp = requests.post(
        f"{BASE_URL}/v2/checkout/orders/{paypal_order_id}/capture",
        headers=_headers(),
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()
