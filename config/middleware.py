import json
import time
from pathlib import Path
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
        try:
            response = self.get_response(request)
        except Exception as exc:
            # #region agent log
            try:
                payload = {
                    "sessionId": "7f6867",
                    "runId": "admin-login",
                    "hypothesisId": "A",
                    "location": "config/middleware.py:DecodePathMiddleware",
                    "message": "request exception",
                    "data": {
                        "path": request.path,
                        "method": request.method,
                        "exc": type(exc).__name__,
                        "detail": str(exc)[:300],
                    },
                    "timestamp": int(time.time() * 1000),
                }
                with Path(__file__).resolve().parents[1].joinpath("debug-7f6867.log").open("a", encoding="utf-8") as log:
                    log.write(json.dumps(payload) + "\n")
            except Exception:
                pass
            # #endregion
            raise
        # #region agent log
        if request.path.startswith("/admin") and request.method == "POST":
            try:
                payload = {
                    "sessionId": "7f6867",
                    "runId": "post-fix",
                    "hypothesisId": "A",
                    "location": "config/middleware.py:DecodePathMiddleware",
                    "message": "admin post finished",
                    "data": {"path": request.path, "status": response.status_code},
                    "timestamp": int(time.time() * 1000),
                }
                with Path(__file__).resolve().parents[1].joinpath("debug-7f6867.log").open("a", encoding="utf-8") as log:
                    log.write(json.dumps(payload) + "\n")
            except Exception:
                pass
        # #endregion
        return response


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
