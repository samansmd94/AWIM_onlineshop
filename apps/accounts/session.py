from django.conf import settings
from django.contrib.auth import BACKEND_SESSION_KEY
from django.contrib.auth.backends import BaseBackend
from django.contrib.auth.models import AnonymousUser
from django.contrib.sessions.middleware import SessionMiddleware
from django.urls import reverse
from django.utils.functional import SimpleLazyObject

from .models import User

CUSTOMER_BACKEND = "apps.accounts.session.CustomerBackend"
ADMIN_BACKEND = "django.contrib.auth.backends.ModelBackend"
SESSION_CONTEXT = "green_jewelry_context"


class ContextSessionMiddleware(SessionMiddleware):
    def process_request(self, request):
        admin_root = reverse("admin:index")
        request.admin_context = request.path == admin_root.rstrip("/") or request.path.startswith(
            admin_root
        )
        name = self.cookie_name(request)
        request.session = self.SessionStore(request.COOKIES.get(name))
        context = "admin" if request.admin_context else "customer"
        backend = ADMIN_BACKEND if request.admin_context else CUSTOMER_BACKEND
        if request.session.session_key and (
            request.session.get(SESSION_CONTEXT) != context
            or request.session.get(BACKEND_SESSION_KEY, backend) != backend
        ):
            request.session = self.SessionStore()

    def process_response(self, request, response):
        if request.session.modified and not request.session.is_empty():
            request.session[SESSION_CONTEXT] = "admin" if request.admin_context else "customer"
            if request.admin_context:
                request.session.set_expiry(0)
        if not request.admin_context:
            return super().process_response(request, response)

        customer_name = settings.SESSION_COOKIE_NAME
        admin_name = self.cookie_name(request)
        cookies = request.COOKIES
        request.COOKIES = {customer_name: cookies[admin_name]} if admin_name in cookies else {}
        try:
            response = super().process_response(request, response)
        finally:
            request.COOKIES = cookies
        if customer_name in response.cookies:
            cookie = response.cookies.pop(customer_name)
            response.cookies[admin_name] = cookie.value
            response.cookies[admin_name].update(cookie)
            response.cookies[admin_name]["path"] = reverse("admin:index")
        return response

    @staticmethod
    def cookie_name(request):
        return (
            settings.ADMIN_SESSION_COOKIE_NAME
            if request.admin_context
            else (settings.SESSION_COOKIE_NAME)
        )


class CustomerBackend(BaseBackend):
    def get_user(self, user_id):
        return User.objects.filter(
            pk=user_id, is_active=True, mobile_verified_at__isnull=False
        ).first()


class CustomerPrincipal(AnonymousUser):
    is_authenticated = True
    is_anonymous = False
    is_active = True

    def __init__(self, identity):
        self.pk = self.id = identity.pk
        self.mobile = identity.mobile

    def get_user_permissions(self, obj=None):
        return set()

    def get_all_permissions(self, obj=None):
        return set()

    def has_perm(self, perm, obj=None):
        return False

    def has_module_perms(self, module):
        return False

    async def aget_user_permissions(self, obj=None):
        return set()

    async def aget_all_permissions(self, obj=None):
        return set()

    async def ahas_perm(self, perm, obj=None):
        return False

    async def ahas_module_perms(self, module):
        return False

    def get_username(self):
        return self.mobile

    def __str__(self):
        return self.mobile


class CustomerPrincipalMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.admin_context:
            request.customer_identity = request.user
            identity = request.customer_identity
            request.user = SimpleLazyObject(
                lambda: CustomerPrincipal(identity) if identity.is_authenticated else identity
            )

            auth_user = request.auser

            async def customer_user():
                user = await auth_user()
                return CustomerPrincipal(user) if user.is_authenticated else user

            request.auser = customer_user
        return self.get_response(request)
