from django.utils import timezone
from rest_framework import serializers

from apps.companies.models import Company
from apps.companies.serializers import CompanyMinimalSerializer
from .models import Job


class JobListSerializer(serializers.ModelSerializer):
    """Lightweight payload used for the job listing / search results grid."""

    company = CompanyMinimalSerializer(read_only=True)
    employment_type_display = serializers.CharField(
        source="get_employment_type_display", read_only=True
    )
    minimum_experience_display = serializers.CharField(
        source="get_minimum_experience_display", read_only=True
    )

    class Meta:
        model = Job
        fields = [
            "id",
            "title",
            "position",
            "company",
            "employment_type",
            "employment_type_display",
            "location",
            "is_remote",
            "minimum_experience",
            "minimum_experience_display",
            "active_until",
            "created_at",
        ]


class JobDetailSerializer(serializers.ModelSerializer):
    """Full payload used for the job detail page."""

    company = CompanyMinimalSerializer(read_only=True)
    employment_type_display = serializers.CharField(
        source="get_employment_type_display", read_only=True
    )
    minimum_experience_display = serializers.CharField(
        source="get_minimum_experience_display", read_only=True
    )
    is_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = Job
        fields = [
            "id",
            "title",
            "position",
            "company",
            "employment_type",
            "employment_type_display",
            "required_candidates",
            "active_until",
            "is_active",
            "location",
            "is_remote",
            "description",
            "salary_min",
            "salary_max",
            "show_salary",
            "minimum_experience",
            "minimum_experience_display",
            "created_at",
            "updated_at",
        ]


class JobWriteSerializer(serializers.ModelSerializer):
    """Used for create/update (POST, PUT, PATCH). Accepts company_id."""

    company_id = serializers.PrimaryKeyRelatedField(
        source="company",
        queryset=Company.objects.all(),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Job
        fields = [
            "id",
            "title",
            "position",
            "company_id",
            "employment_type",
            "required_candidates",
            "active_until",
            "location",
            "is_remote",
            "description",
            "salary_min",
            "salary_max",
            "show_salary",
            "minimum_experience",
        ]
        read_only_fields = ["id"]

    def validate_title(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Title cannot be empty.")
        return value

    def validate_required_candidates(self, value):
        if value < 1:
            raise serializers.ValidationError("Required candidates must be at least 1.")
        return value

    def validate_active_until(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError("Active until date cannot be in the past.")
        return value

    def validate_salary_min(self, value):
        if value < 0:
            raise serializers.ValidationError("Minimum salary cannot be negative.")
        return value

    def validate(self, attrs):
        salary_min = attrs.get("salary_min", getattr(self.instance, "salary_min", None))
        salary_max = attrs.get("salary_max", getattr(self.instance, "salary_max", None))

        if salary_max is not None and salary_min is not None and salary_max < salary_min:
            raise serializers.ValidationError(
                {"salary_max": "Maximum salary cannot be less than minimum salary."}
            )

        return attrs

    def to_representation(self, instance):
        # After a successful create/update, respond with the richer detail
        # shape rather than echoing back raw IDs.
        return JobDetailSerializer(instance, context=self.context).data
