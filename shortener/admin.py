from django.contrib import admin

from .models import ShortLink


@admin.register(ShortLink)
class ShortLinkAdmin(admin.ModelAdmin):
    list_display = ("code", "original_url", "created_at", "owner")
    readonly_fields = ("code", "created_at")
