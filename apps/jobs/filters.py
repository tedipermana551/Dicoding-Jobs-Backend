import django_filters as filters

from .models import Job


class JobFilter(filters.FilterSet):
    """
    Supported query params, e.g.:
        /api/jobs/?employment_type=full_time
        /api/jobs/?position=Android+Developer
        /api/jobs/?location=Bandung
        /api/jobs/?is_remote=true
        /api/jobs/?minimum_experience=1-3
        /api/jobs/?company=2
        /api/jobs/?active=true          (only vacancies still open)
    """

    position = filters.CharFilter(field_name="position", lookup_expr="icontains")
    location = filters.CharFilter(field_name="location", lookup_expr="icontains")
    active = filters.BooleanFilter(method="filter_active")

    class Meta:
        model = Job
        fields = [
            "employment_type",
            "position",
            "location",
            "is_remote",
            "minimum_experience",
            "company",
        ]

    def filter_active(self, queryset, name, value):
        from django.utils import timezone

        if value:
            return queryset.filter(active_until__gte=timezone.localdate())
        return queryset.filter(active_until__lt=timezone.localdate())
