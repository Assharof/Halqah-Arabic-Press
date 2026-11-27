from django.utils import translation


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
