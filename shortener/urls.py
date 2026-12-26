from django.urls import path

from .auth_views import LoginView, RegisterView
from .views import ListMyLinksView, ShortLinkCreateView, redirect_by_code

urlpatterns = [
    # Listed before the code route so the API path is never treated as a code.
    path("api/links/", ShortLinkCreateView.as_view(), name="short-link-create"),
    path("api/links/mine/", ListMyLinksView.as_view(), name="short-link-mine"),
    path("api/auth/register/", RegisterView.as_view(), name="auth-register"),
    path("api/auth/login/", LoginView.as_view(), name="auth-login"),
    path("<str:code>/", redirect_by_code, name="short-link-redirect"),
]
