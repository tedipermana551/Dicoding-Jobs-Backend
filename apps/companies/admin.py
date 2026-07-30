from django.contrib import admin

from .models import Company


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ["name", "sector", "location", "employee_count", "created_at"]
    search_fields = ["name", "sector", "location"]
    list_filter = ["sector", "employee_count"]
