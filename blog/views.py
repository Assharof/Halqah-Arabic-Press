from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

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
    post = get_object_or_404(Post.published.all(), slug=slug)
    return render(request, "blog/article.html", {"post": post})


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
