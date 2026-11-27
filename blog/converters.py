class UnicodeSlugConverter:
    """Match Arabic and other unicode slugs. Django's built-in slug is ASCII-only."""

    regex = r"[^/]+"

    def to_python(self, value):
        return value

    def to_url(self, value):
        return value
