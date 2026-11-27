from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.http import Http404, HttpResponse
from django.utils._os import safe_join
from django.views.static import serve

urlpatterns = [
    path("admin/", admin.site.urls),
    path("ckeditor5/", include("django_ckeditor_5.urls")),
    path("", include("blog.urls")),
]

def media_file(request, path):
    """Serve a cover from disk, then from the hosted database."""
    try:
        safe_join(settings.MEDIA_ROOT, path)
    except ValueError:
        raise Http404
    disk = settings.MEDIA_ROOT / path
    if disk.is_file():
        return serve(request, path, document_root=settings.MEDIA_ROOT)
    from blog.models import StoredFile

    stored = StoredFile.objects.filter(name=path).first()
    if stored is None:
        raise Http404
    content_type = stored.content_type or "application/octet-stream"
    return HttpResponse(bytes(stored.content), content_type=content_type)


urlpatterns += [
    re_path(r"^media/(?P<path>.*)$", media_file),
]

admin.site.site_header = "Halqah"
admin.site.site_title = "Halqah"
admin.site.index_title = "Blog administration"
