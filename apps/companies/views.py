from rest_framework import viewsets
from rest_framework.filters import SearchFilter

from core.responses import success_response
from .models import Company
from .serializers import CompanySerializer


class CompanyViewSet(viewsets.ModelViewSet):
    """
    Basic CRUD for companies. Job vacancies reference a company, so this
    is exposed mainly to let the frontend list/create companies when
    building the "create vacancy" form's company selector.
    """

    queryset = Company.objects.all()
    serializer_class = CompanySerializer
    filter_backends = [SearchFilter]
    search_fields = ["name", "sector", "location"]

    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        # super().list already returns the paginated envelope via
        # StandardResultsPagination, so just pass it through.
        return response

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return success_response(serializer.data, message="Company retrieved successfully")

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return success_response(
            serializer.data, message="Company created successfully", status_code=201
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return success_response(serializer.data, message="Company updated successfully")

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        return success_response(None, message="Company deleted successfully", status_code=200)
