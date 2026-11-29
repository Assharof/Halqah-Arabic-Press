from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field


def unique_slug(model, value, instance_pk=None):
    base = slugify(value, allow_unicode=True) or "madkhal"
    slug = base
    number = 2
    queryset = model.objects.all()
    if instance_pk:
        queryset = queryset.exclude(pk=instance_pk)
    while queryset.filter(slug=slug).exists():
        slug = f"{base}-{number}"
        number += 1
    return slug


class StoredFile(models.Model):
    """File bytes for uploads that cannot be written to the server disk."""

    name = models.CharField(max_length=255, unique=True)
    content = models.BinaryField()
    content_type = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name = "Stored file"
        verbose_name_plural = "Stored files"

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField("Name", max_length=120)
    slug = models.SlugField("Slug", max_length=140, unique=True, allow_unicode=True, blank=True)
    description = models.CharField("Short description", max_length=280, blank=True)
    position = models.PositiveSmallIntegerField("Order", default=0)

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["position", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Category, self.name, self.pk)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("category", kwargs={"slug": self.slug})


class PublishedManager(models.Manager):
    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(status="published", published_at__lte=timezone.now())
        )


class Post(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    title = models.CharField("Title", max_length=220)
    slug = models.SlugField("Slug", max_length=240, unique=True, allow_unicode=True, blank=True)
    excerpt = models.CharField("Excerpt", max_length=300)
    body = CKEditor5Field("Body", config_name="default")
    cover = models.ImageField("Cover", upload_to="covers/%Y/%m/", blank=True)
    writer = models.CharField("Writer", max_length=160, blank=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Posted by",
        on_delete=models.PROTECT,
        related_name="posts",
    )
    category = models.ForeignKey(
        Category,
        verbose_name="Category",
        on_delete=models.PROTECT,
        related_name="posts",
    )
    status = models.CharField(
        "Status",
        max_length=12,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    published_at = models.DateTimeField("Published at", blank=True, null=True)
    created_at = models.DateTimeField("Created at", auto_now_add=True)
    updated_at = models.DateTimeField("Updated at", auto_now=True)

    objects = models.Manager()
    published = PublishedManager()

    class Meta:
        verbose_name = "Post"
        verbose_name_plural = "Posts"
        ordering = ["-published_at", "-pk"]
        indexes = [
            models.Index(fields=["status", "published_at"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Post, self.title, self.pk)
        if self.status == self.Status.PUBLISHED and self.published_at is None:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("article", kwargs={"slug": self.slug})

    @property
    def author_name(self):
        name = self.author.get_full_name().strip()
        return name or self.author.get_username()

    @property
    def writer_name(self):
        return self.writer.strip() or self.author_name

    @property
    def opening_text(self):
        from django.utils.html import strip_tags

        text = " ".join(strip_tags(self.body or "").split()) or self.excerpt
        if len(text) > 200:
            return text[:197].rstrip() + "…"
        return text


class Comment(models.Model):
    post = models.ForeignKey(
        Post,
        verbose_name="Post",
        on_delete=models.CASCADE,
        related_name="comments",
    )
    name = models.CharField("Name", max_length=80)
    body = models.TextField("Comment", max_length=1000)
    created_at = models.DateTimeField("Created at", auto_now_add=True)

    class Meta:
        verbose_name = "Comment"
        verbose_name_plural = "Comments"
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.name}: {self.body[:40]}"
