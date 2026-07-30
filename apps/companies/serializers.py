from rest_framework import serializers

from .models import Company


class CompanySerializer(serializers.ModelSerializer):
    employee_count_display = serializers.CharField(
        source="get_employee_count_display", read_only=True
    )

    class Meta:
        model = Company
        fields = [
            "id",
            "name",
            "logo",
            "sector",
            "location",
            "employee_count",
            "employee_count_display",
            "website",
            "description",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class CompanyMinimalSerializer(serializers.ModelSerializer):
    """Lightweight representation embedded inside job list/detail payloads."""

    class Meta:
        model = Company
        fields = ["id", "name", "logo", "sector", "location", "employee_count"]
