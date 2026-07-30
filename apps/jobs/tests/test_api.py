from datetime import timedelta

import pytest
from django.utils import timezone

from apps.companies.tests.factories import CompanyFactory
from apps.jobs.models import Job
from apps.jobs.tests.factories import JobFactory

pytestmark = pytest.mark.django_db


def valid_payload(**overrides):
    payload = {
        "title": "Android Developer",
        "position": "Android Developer",
        "employment_type": "full_time",
        "required_candidates": 2,
        "active_until": str(timezone.localdate() + timedelta(days=30)),
        "location": "Bandung",
        "is_remote": False,
        "description": "<p>Build Android apps.</p>",
        "salary_min": 8000000,
        "salary_max": 15000000,
        "show_salary": True,
        "minimum_experience": "1-3",
    }
    payload.update(overrides)
    return payload


class TestJobListEndpoint:
    def test_list_is_empty_when_no_jobs_exist(self, api_client):
        response = api_client.get("/api/jobs/")
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert body["data"] == []
        assert body["pagination"]["count"] == 0
        assert body["message"] == "No data found"

    def test_list_returns_created_jobs(self, api_client):
        JobFactory(title="Android Developer")
        JobFactory(title="iOS Developer")

        response = api_client.get("/api/jobs/")
        body = response.json()

        assert response.status_code == 200
        assert body["pagination"]["count"] == 2
        titles = {job["title"] for job in body["data"]}
        assert titles == {"Android Developer", "iOS Developer"}

    def test_search_filters_by_title(self, api_client):
        JobFactory(title="Android Developer")
        JobFactory(title="Product Manager")

        response = api_client.get("/api/jobs/", {"search": "Android"})
        body = response.json()

        assert body["pagination"]["count"] == 1
        assert body["data"][0]["title"] == "Android Developer"

    def test_search_with_no_matches_returns_empty_with_message(self, api_client):
        JobFactory(title="Android Developer")

        response = api_client.get("/api/jobs/", {"search": "Nonexistent Role"})
        body = response.json()

        assert response.status_code == 200
        assert body["data"] == []
        assert body["message"] == "No data found"

    def test_filter_by_employment_type(self, api_client):
        JobFactory(employment_type=Job.EmploymentType.FULL_TIME)
        JobFactory(employment_type=Job.EmploymentType.INTERN)

        response = api_client.get("/api/jobs/", {"employment_type": "intern"})
        body = response.json()

        assert body["pagination"]["count"] == 1
        assert body["data"][0]["employment_type"] == "intern"

    def test_filter_by_minimum_experience(self, api_client):
        JobFactory(minimum_experience=Job.Experience.LESS_THAN_1)
        JobFactory(minimum_experience=Job.Experience.FOUR_TO_FIVE)

        response = api_client.get("/api/jobs/", {"minimum_experience": "4-5"})
        body = response.json()

        assert body["pagination"]["count"] == 1
        assert body["data"][0]["minimum_experience"] == "4-5"

    def test_filter_by_is_remote(self, api_client):
        JobFactory(is_remote=True)
        JobFactory(is_remote=False)

        response = api_client.get("/api/jobs/", {"is_remote": "true"})
        body = response.json()

        assert body["pagination"]["count"] == 1
        assert body["data"][0]["is_remote"] is True

    def test_pagination_respects_page_size(self, api_client):
        JobFactory.create_batch(15)

        response = api_client.get("/api/jobs/", {"page_size": 5})
        body = response.json()

        assert len(body["data"]) == 5
        assert body["pagination"]["count"] == 15
        assert body["pagination"]["total_pages"] == 3

    def test_ordering_by_title_ascending(self, api_client):
        JobFactory(title="Zebra Role")
        JobFactory(title="Alpha Role")

        response = api_client.get("/api/jobs/", {"ordering": "title"})
        titles = [job["title"] for job in response.json()["data"]]

        assert titles == ["Alpha Role", "Zebra Role"]


class TestJobCreateEndpoint:
    def test_create_with_valid_data_returns_201(self, api_client):
        response = api_client.post("/api/jobs/", valid_payload(), format="json")
        body = response.json()

        assert response.status_code == 201
        assert body["success"] is True
        assert body["data"]["title"] == "Android Developer"
        assert Job.objects.count() == 1

    def test_create_links_to_an_existing_company(self, api_client):
        company = CompanyFactory(name="Dicoding Indonesia")

        response = api_client.post(
            "/api/jobs/", valid_payload(company_id=company.id), format="json"
        )
        body = response.json()

        assert response.status_code == 201
        assert body["data"]["company"]["name"] == "Dicoding Indonesia"

    def test_create_without_company_is_allowed(self, api_client):
        response = api_client.post("/api/jobs/", valid_payload(), format="json")
        body = response.json()

        assert response.status_code == 201
        assert body["data"]["company"] is None

    def test_create_with_blank_title_returns_400(self, api_client):
        response = api_client.post(
            "/api/jobs/", valid_payload(title=""), format="json"
        )
        body = response.json()

        assert response.status_code == 400
        assert body["success"] is False
        assert any("title" in err for err in body["errors"])

    def test_create_with_salary_max_below_min_returns_400(self, api_client):
        response = api_client.post(
            "/api/jobs/",
            valid_payload(salary_min=10_000_000, salary_max=1_000_000),
            format="json",
        )
        body = response.json()

        assert response.status_code == 400
        assert any("salary_max" in err for err in body["errors"])

    def test_create_with_missing_required_field_returns_400(self, api_client):
        payload = valid_payload()
        del payload["location"]

        response = api_client.post("/api/jobs/", payload, format="json")

        assert response.status_code == 400
        assert response.json()["success"] is False


class TestJobDetailEndpoint:
    def test_retrieve_existing_job_returns_200(self, api_client):
        job = JobFactory(title="Product Engineer")

        response = api_client.get(f"/api/jobs/{job.id}/")
        body = response.json()

        assert response.status_code == 200
        assert body["data"]["title"] == "Product Engineer"
        assert body["data"]["id"] == job.id

    def test_retrieve_missing_job_returns_404_with_error_envelope(self, api_client):
        response = api_client.get("/api/jobs/999999/")
        body = response.json()

        assert response.status_code == 404
        assert body["success"] is False
        assert "errors" in body


class TestJobUpdateEndpoint:
    def test_patch_updates_a_single_field(self, api_client):
        job = JobFactory(required_candidates=1)

        response = api_client.patch(
            f"/api/jobs/{job.id}/", {"required_candidates": 5}, format="json"
        )
        body = response.json()

        assert response.status_code == 200
        assert body["data"]["required_candidates"] == 5
        job.refresh_from_db()
        assert job.required_candidates == 5

    def test_put_replaces_the_whole_job(self, api_client):
        job = JobFactory(title="Old Title")

        response = api_client.put(
            f"/api/jobs/{job.id}/", valid_payload(title="New Title"), format="json"
        )
        body = response.json()

        assert response.status_code == 200
        assert body["data"]["title"] == "New Title"

    def test_update_with_invalid_data_returns_400_and_leaves_record_unchanged(self, api_client):
        job = JobFactory(title="Untouched Title")

        response = api_client.patch(
            f"/api/jobs/{job.id}/", {"required_candidates": 0}, format="json"
        )

        assert response.status_code == 400
        job.refresh_from_db()
        assert job.title == "Untouched Title"


class TestJobDeleteEndpoint:
    def test_delete_removes_the_job(self, api_client):
        job = JobFactory()

        response = api_client.delete(f"/api/jobs/{job.id}/")

        assert response.status_code == 200
        assert response.json()["success"] is True
        assert not Job.objects.filter(id=job.id).exists()

    def test_delete_missing_job_returns_404(self, api_client):
        response = api_client.delete("/api/jobs/999999/")
        assert response.status_code == 404