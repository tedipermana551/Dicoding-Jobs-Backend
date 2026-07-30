from datetime import timedelta

import pytest
from django.utils import timezone

from apps.companies.tests.factories import CompanyFactory
from apps.jobs.serializers import JobWriteSerializer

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


class TestJobWriteSerializerValidation:
    def test_valid_payload_passes(self):
        serializer = JobWriteSerializer(data=valid_payload())
        assert serializer.is_valid(), serializer.errors

    def test_blank_title_is_rejected(self):
        serializer = JobWriteSerializer(data=valid_payload(title="   "))
        assert not serializer.is_valid()
        assert "title" in serializer.errors

    def test_required_candidates_below_one_is_rejected(self):
        serializer = JobWriteSerializer(data=valid_payload(required_candidates=0))
        assert not serializer.is_valid()
        assert "required_candidates" in serializer.errors

    def test_active_until_in_the_past_is_rejected(self):
        past_date = str(timezone.localdate() - timedelta(days=1))
        serializer = JobWriteSerializer(data=valid_payload(active_until=past_date))
        assert not serializer.is_valid()
        assert "active_until" in serializer.errors

    def test_negative_salary_min_is_rejected(self):
        serializer = JobWriteSerializer(data=valid_payload(salary_min=-100))
        assert not serializer.is_valid()
        assert "salary_min" in serializer.errors

    def test_salary_max_below_salary_min_is_rejected(self):
        serializer = JobWriteSerializer(
            data=valid_payload(salary_min=10_000_000, salary_max=5_000_000)
        )
        assert not serializer.is_valid()
        assert "salary_max" in serializer.errors

    def test_salary_max_omitted_is_allowed(self):
        payload = valid_payload()
        del payload["salary_max"]
        serializer = JobWriteSerializer(data=payload)
        assert serializer.is_valid(), serializer.errors

    def test_company_id_is_optional(self):
        serializer = JobWriteSerializer(data=valid_payload())
        assert serializer.is_valid(), serializer.errors
        job = serializer.save()
        assert job.company is None

    def test_company_id_accepts_an_existing_company(self):
        company = CompanyFactory()
        serializer = JobWriteSerializer(data=valid_payload(company_id=company.id))
        assert serializer.is_valid(), serializer.errors
        job = serializer.save()
        assert job.company_id == company.id

    def test_missing_required_field_is_rejected(self):
        payload = valid_payload()
        del payload["employment_type"]
        serializer = JobWriteSerializer(data=payload)
        assert not serializer.is_valid()
        assert "employment_type" in serializer.errors