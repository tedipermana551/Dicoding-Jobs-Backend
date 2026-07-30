import factory

from apps.companies.models import Company


class CompanyFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Company
        django_get_or_create = ("name",)

    name = factory.Sequence(lambda n: f"Test Company {n}")
    sector = "Technology"
    location = "Bandung"
    employee_count = Company.EmployeeCount.SIZE_50_100
    website = "https://example.com"