from django.conf import settings


class SmsUnavailable(Exception):
    pass


def send_otp(mobile, code):
    if not (settings.DEBUG and settings.OTP_CONSOLE_SMS):
        raise SmsUnavailable
    print(f"[development SMS] {mobile[:4]}***{mobile[-2:]} sign-in code: {code}", flush=True)
