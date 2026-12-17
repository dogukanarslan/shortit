from django.urls import path

from .views import ShortLinkCreateView, redirect_by_code

urlpatterns = [
    # Listed before the code route so the API path is never treated as a code.
    path("api/links/", ShortLinkCreateView.as_view(), name="short-link-create"),
    path("<str:code>/", redirect_by_code, name="short-link-redirect"),
]
