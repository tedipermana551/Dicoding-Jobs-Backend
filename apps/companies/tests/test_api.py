import pytest

from apps.companies.models import Company
from apps.companies.tests.factories import CompanyFactory

pytestmark = pytest.mark.django_db


class TestCompanyEndpoints:
    def test_create_company(self, api_client):
        payload = {
            "name": "Dicoding Indonesia",
            "sector": "Technology",
            "location": "Bandung",
            "employee_count": "50-100",
        }

        response = api_client.post("/api/companies/", payload, format="json")
        body = response.json()

        assert response.status_code == 201
        assert body["data"]["name"] == "Dicoding Indonesia"
        assert Company.objects.count() == 1

    def test_list_companies(self, api_client):
        CompanyFactory(name="Dicoding Indonesia")
        CompanyFactory(name="Another Company")

        response = api_client.get("/api/companies/")
        body = response.json()

        assert body["pagination"]["count"] == 2

    def test_search_companies_by_name(self, api_client):
        CompanyFactory(name="Dicoding Indonesia")
        CompanyFactory(name="Another Company")

        response = api_client.get("/api/companies/", {"search": "Dicoding"})
        body = response.json()

        assert body["pagination"]["count"] == 1
        assert body["data"][0]["name"] == "Dicoding Indonesia"

    def test_delete_company(self, api_client):
        company = CompanyFactory()

        response = api_client.delete(f"/api/companies/{company.id}/")

        assert response.status_code == 200
        assert not Company.objects.filter(id=company.id).exists()