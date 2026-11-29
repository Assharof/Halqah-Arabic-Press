from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static

from .forms import CommentForm
from .models import Category, Post

User = get_user_model()
PAGE_SIZE = 6


def _page(request, queryset):
    paginator = Paginator(queryset, PAGE_SIZE)
    return paginator.get_page(request.GET.get("page"))


def home(request):
    return render(
        request,
        "blog/home.html",
        {"page_obj": _page(request, Post.published.all())},
    )


def article(request, slug):
    post = get_object_or_404(Post.published.select_related("author", "category"), slug=slug)
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.save()
            return redirect(post.get_absolute_url() + "#comments")
    else:
        form = CommentForm()
    related = list(
        Post.published.filter(category=post.category).exclude(pk=post.pk).select_related("category")[:3]
    )
    if len(related) < 3:
        related.extend(
            Post.published.exclude(pk=post.pk)
            .exclude(pk__in=[item.pk for item in related])
            .select_related("category")[: 3 - len(related)]
        )
    share_url = request.build_absolute_uri(post.get_absolute_url())
    if post.cover:
        share_image = request.build_absolute_uri(post.cover.url)
    else:
        share_image = request.build_absolute_uri(static("blog/logo.png"))
    return render(
        request,
        "blog/article.html",
        {
            "post": post,
            "form": form,
            "comments": post.comments.all(),
            "related_posts": related,
            "share_url": share_url,
            "share_image": share_image,
            "share_text": f"{post.title}\n{post.opening_text}",
        },
    )


def category(request, slug):
    category_obj = get_object_or_404(Category, slug=slug)
    posts = Post.published.filter(category=category_obj)
    return render(
        request,
        "blog/category.html",
        {
            "category": category_obj,
            "page_obj": _page(request, posts),
        },
    )


def author(request, username):
    author_obj = get_object_or_404(User, username=username)
    posts = Post.published.filter(author=author_obj)
    name = author_obj.get_full_name().strip() or author_obj.get_username()
    return render(
        request,
        "blog/author.html",
        {
            "author": author_obj,
            "author_name": name,
            "page_obj": _page(request, posts),
        },
    )


def search(request):
    query = request.GET.get("q", "").strip()
    if query:
        posts = Post.published.filter(
            Q(title__icontains=query)
            | Q(excerpt__icontains=query)
            | Q(body__icontains=query)
        )
    else:
        posts = Post.published.none()
    return render(
        request,
        "blog/search.html",
        {
            "query": query,
            "page_obj": _page(request, posts),
        },
    )
