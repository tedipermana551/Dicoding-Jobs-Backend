from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.filters import OrderingFilter, SearchFilter

from core.responses import success_response
from .filters import JobFilter
from .models import Job
from .serializers import JobDetailSerializer, JobListSerializer, JobWriteSerializer


class JobViewSet(viewsets.ModelViewSet):
    """
    CRUD + browse endpoints for job vacancies.

    list:     GET    /api/jobs/              (paginated, filterable, searchable)
    retrieve: GET    /api/jobs/{id}/
    create:   POST   /api/jobs/
    update:   PUT    /api/jobs/{id}/
    partial:  PATCH  /api/jobs/{id}/
    destroy:  DELETE /api/jobs/{id}/

    Query params:
        ?search=<text>                search by job title (also matches position)
        ?employment_type=full_time
        ?position=<text>
        ?location=<text>
        ?is_remote=true|false
        ?minimum_experience=1-3
        ?company=<company_id>
        ?active=true|false
        ?ordering=created_at|-created_at|active_until|-active_until|title|-title
        ?page=<n>&page_size=<n>
    """

    queryset = Job.objects.select_related("company").all()
    filterset_class = JobFilter
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ["title", "position"]
    ordering_fields = ["created_at", "active_until", "title", "salary_min"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        if self.action == "list":
            return JobListSerializer
        if self.action in ("create", "update", "partial_update"):
            return JobWriteSerializer
        return JobDetailSerializer

    def list(self, request, *args, **kwargs):
        # Falls through to DRF's generic list(), which already returns the
        # paginated envelope from StandardResultsPagination (including the
        # "No data found" message when the filtered queryset is empty).
        return super().list(request, *args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return success_response(serializer.data, message="Job retrieved successfully")

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        job = serializer.save()
        return success_response(
            self.get_serializer(job).data,
            message="Job vacancy created successfully",
            status_code=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        job = serializer.save()
        return success_response(
            self.get_serializer(job).data, message="Job vacancy updated successfully"
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        return success_response(
            None, message="Job vacancy deleted successfully", status_code=status.HTTP_200_OK
        )
