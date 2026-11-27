from django.urls import path, register_converter

from . import views
from .converters import UnicodeSlugConverter

register_converter(UnicodeSlugConverter, "uslug")

urlpatterns = [
    path("", views.home, name="home"),
    path("maqal/<uslug:slug>/", views.article, name="article"),
    path("qism/<uslug:slug>/", views.category, name="category"),
    path("katib/<str:username>/", views.author, name="author"),
    path("bahth/", views.search, name="search"),
]
