from django.contrib import admin

from .models import Job


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "position",
        "company",
        "employment_type",
        "location",
        "is_remote",
        "active_until",
        "created_at",
    ]
    list_filter = ["employment_type", "is_remote", "minimum_experience"]
    search_fields = ["title", "position", "location"]
    date_hierarchy = "created_at"
