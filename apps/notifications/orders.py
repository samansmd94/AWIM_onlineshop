"""Order event delivery to a simulated sink. Never use the OTP template."""

from apps.orders.models import OperationalEvent


def notify(history):
    return OperationalEvent.objects.get_or_create(
        key=f"history:{history.pk}",
        defaults={
            "order_id": history.order_id,
            "kind": "simulated",
            "note": history.order.get_fulfillment_display()
            + " · "
            + history.order.get_payment_display(),
        },
    )[0]
