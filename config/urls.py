from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse


def api_root(request):
    return JsonResponse(
        {
            "success": True,
            "message": "Dicoding Jobs API",
            "endpoints": {
                "jobs": "/api/jobs/",
                "job_detail": "/api/jobs/<id>/",
                "companies": "/api/companies/",
                "admin": "/admin/",
            },
        }
    )


urlpatterns = [
    path("", api_root, name="api-root"),
    path("admin/", admin.site.urls),
    path("api/", include("apps.jobs.urls")),
    path("api/", include("apps.companies.urls")),
]
