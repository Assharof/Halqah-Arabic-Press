from urllib.parse import unquote

from django.utils import translation


class DecodePathMiddleware:
    """Vercel delivers Unicode paths percent-encoded, so Arabic slugs never match."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.path_info = unquote(request.path_info)
        request.path = unquote(request.path)
        request.META["PATH_INFO"] = request.path_info
        return self.get_response(request)


class AdminEnglishMiddleware:
    """English for the staff panel; Arabic for the public site."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith("/admin") or request.path.startswith("/ckeditor5"):
            language = "en"
        else:
            language = "ar"
        translation.activate(language)
        request.LANGUAGE_CODE = language
        response = self.get_response(request)
        response.headers["Content-Language"] = language
        return response
