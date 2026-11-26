from django.contrib import admin

from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "total", "currency", "status", "payer_email", "created_at")
    list_filter = ("status", "currency")
    search_fields = ("paypal_order_id", "payer_email")
    readonly_fields = ("created_at", "updated_at")
