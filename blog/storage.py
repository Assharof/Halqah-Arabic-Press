import json
import mimetypes
import time
from pathlib import Path
from urllib.parse import quote

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils._os import safe_join


class DatabaseStorage(Storage):
    """Save uploads in the hosted database. The Vercel disk cannot be written."""

    def _path(self, name):
        relative = name.replace("\\", "/").lstrip("/")
        safe_join(settings.MEDIA_ROOT, relative)
        return relative

    def _open(self, name, mode="rb"):
        from blog.models import StoredFile

        stored = StoredFile.objects.get(name=self._path(name))
        return ContentFile(bytes(stored.content))

    def _save(self, name, content):
        from blog.models import StoredFile

        relative = self._path(name)
        payload = content.read()
        content_type = mimetypes.guess_type(relative)[0] or "application/octet-stream"
        StoredFile.objects.update_or_create(
            name=relative,
            defaults={"content": payload, "content_type": content_type},
        )
        # region agent log
        try:
            with Path(settings.BASE_DIR, "debug-7f6867.log").open("a", encoding="utf-8") as log:
                log.write(
                    json.dumps(
                        {
                            "sessionId": "7f6867",
                            "runId": "post-fix",
                            "hypothesisId": "A",
                            "location": "blog/storage.py:_save",
                            "message": "cover stored in database",
                            "data": {"name": relative, "bytes": len(payload)},
                            "timestamp": int(time.time() * 1000),
                        }
                    )
                    + "\n"
                )
        except OSError:
            pass
        # endregion
        return relative

    def exists(self, name):
        from blog.models import StoredFile

        relative = self._path(name)
        if (Path(settings.MEDIA_ROOT) / relative).is_file():
            return True
        return StoredFile.objects.filter(name=relative).exists()

    def delete(self, name):
        from blog.models import StoredFile

        StoredFile.objects.filter(name=self._path(name)).delete()

    def url(self, name):
        return settings.MEDIA_URL + quote(self._path(name))

    def size(self, name):
        from blog.models import StoredFile

        relative = self._path(name)
        disk = Path(settings.MEDIA_ROOT) / relative
        if disk.is_file():
            return disk.stat().st_size
        return len(bytes(StoredFile.objects.get(name=relative).content))
