from datetime import timedelta

import pytest
from django.utils import timezone

from apps.jobs.tests.factories import JobFactory

pytestmark = pytest.mark.django_db


class TestJobModel:
    def test_str_returns_title(self):
        job = JobFactory(title="Android Developer")
        assert str(job) == "Android Developer"

    def test_is_active_true_when_active_until_is_in_the_future(self):
        job = JobFactory(active_until=timezone.localdate() + timedelta(days=1))
        assert job.is_active is True

    def test_is_active_true_when_active_until_is_today(self):
        job = JobFactory(active_until=timezone.localdate())
        assert job.is_active is True

    def test_is_active_false_when_active_until_is_in_the_past(self):
        job = JobFactory(active_until=timezone.localdate() - timedelta(days=1))
        assert job.is_active is False

    def test_default_ordering_is_newest_first(self):
        older = JobFactory(title="Older Job")
        newer = JobFactory(title="Newer Job")
        titles = list(type(older).objects.values_list("title", flat=True))
        assert titles.index(newer.title) < titles.index(older.title)