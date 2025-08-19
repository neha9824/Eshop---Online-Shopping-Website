from __future__ import absolute_import, unicode_literals
from celery import shared_task
from django.core.mail import send_mail

from .models import *

@shared_task
def send_order_confirmation(order_id):
    order = Order.objects.get(id=order_id)
    send_mail(
        'Order Confirmation',
        f'Thank you for your order #{order.order_id}! Total: ₹{order.total}',
        'from@example.com',
        [order.user.email],
        fail_silently=False,
    )
    


