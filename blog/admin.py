from django.contrib import admin

from .models import Category, Comment, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "position")
    list_editable = ("position",)
    search_fields = ("name", "description")
    prepopulated_fields = {}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "writer", "author", "category", "status", "published_at")
    list_filter = ("status", "category", "published_at")
    search_fields = ("title", "excerpt", "body", "writer")
    autocomplete_fields = ("author", "category")
    date_hierarchy = "published_at"
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        (None, {"fields": ("title", "slug", "excerpt", "body", "cover")}),
        ("Publishing", {"fields": ("writer", "author", "category", "status", "published_at")}),
        ("Record", {"fields": ("created_at", "updated_at")}),
    )

    def get_changeform_initial_data(self, request):
        initial = super().get_changeform_initial_data(request)
        initial.setdefault("author", request.user.pk)
        return initial


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("name", "post", "created_at")
    search_fields = ("name", "body")
    list_filter = ("created_at",)
