from django.db import models


class Order(models.Model):
    """One checkout. Created before payment, marked PAID after PayPal capture."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PAID = "paid", "Paid"
        FAILED = "failed", "Failed"

    # [{"name": "...", "price": "10.00", "quantity": 1}, ...]
    items = models.JSONField(default=list)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="USD")
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )
    paypal_order_id = models.CharField(max_length=64, blank=True, db_index=True)
    payer_email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order #{self.pk} - {self.total} {self.currency} ({self.status})"
