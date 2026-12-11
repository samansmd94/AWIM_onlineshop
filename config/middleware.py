from django.utils.cache import add_never_cache_headers, patch_vary_headers


class PrivateStorefrontMiddleware:
    """Storefront HTML and fragments include session-specific shopping state."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if not request.path.startswith(("/static/", "/media/")):
            add_never_cache_headers(response)
            patch_vary_headers(response, ("Cookie", "HX-Request"))
            from apps.catalog.seo import indexable

            if (
                response.status_code != 200
                or request.headers.get("HX-Request") == "true"
                or not indexable(request)
            ):
                response["X-Robots-Tag"] = "noindex, follow"
        return response
