from django.db import models


class Company(models.Model):
    """
    A company that posts job vacancies. Kept intentionally lightweight -
    this mirrors the company info block shown on the job listing/detail
    pages (logo, name, sector, location, employee count).
    """

    class EmployeeCount(models.TextChoices):
        SIZE_1_10 = "1-10", "1-10 Karyawan"
        SIZE_11_50 = "11-50", "11-50 Karyawan"
        SIZE_50_100 = "50-100", "50-100 Karyawan"
        SIZE_100_500 = "100-500", "100-500 Karyawan"
        SIZE_500_PLUS = "500+", "500+ Karyawan"

    name = models.CharField(max_length=150, unique=True)
    logo = models.URLField(max_length=500, blank=True, null=True)
    sector = models.CharField(max_length=100, help_text="e.g. Technology, Finance, Education")
    location = models.CharField(max_length=150)
    employee_count = models.CharField(
        max_length=20,
        choices=EmployeeCount.choices,
        default=EmployeeCount.SIZE_1_10,
    )
    website = models.URLField(max_length=300, blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Companies"

    def __str__(self):
        return self.name
