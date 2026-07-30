from datetime import timedelta

import factory
from django.utils import timezone

from apps.companies.tests.factories import CompanyFactory
from apps.jobs.models import Job


class JobFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Job

    title = factory.Sequence(lambda n: f"Test Job {n}")
    position = "Backend Developer"
    company = factory.SubFactory(CompanyFactory)
    employment_type = Job.EmploymentType.FULL_TIME
    required_candidates = 1
    active_until = factory.LazyFunction(lambda: timezone.localdate() + timedelta(days=30))
    location = "Bandung"
    is_remote = False
    description = "<p>Test job description.</p>"
    salary_min = 5000000
    salary_max = 10000000
    show_salary = True
    minimum_experience = Job.Experience.ONE_TO_THREE