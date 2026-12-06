from django import template

from apps.orders.dates import jalali_datetime

register = template.Library()
register.filter("jalali_datetime", jalali_datetime)
