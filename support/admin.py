from django.contrib import admin
from .models import Job


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = (
        "id", "title", "company", "location",
        "experience", "job_status", "collection_source",
        "telegram_notified", "whatsapp_notified", "created_at",
    )
    search_fields = ("title", "company", "location", "description")
    list_filter = (
        "collection_source", "job_status",
        "telegram_notified", "whatsapp_notified",
    )
    readonly_fields = ("fingerprint", "created_at", "updated_at", "raw_data")
