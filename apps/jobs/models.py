from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from apps.companies.models import Company


class Job(models.Model):
    class EmploymentType(models.TextChoices):
        FULL_TIME = "full_time", "Full-Time"
        PART_TIME = "part_time", "Part-Time"
        CONTRACT = "contract", "Kontrak"
        INTERN = "intern", "Intern"

    class Experience(models.TextChoices):
        LESS_THAN_1 = "<1", "Kurang dari 1 tahun"
        ONE_TO_THREE = "1-3", "1-3 tahun"
        FOUR_TO_FIVE = "4-5", "4-5 tahun"
        SIX_TO_TEN = "6-10", "6-10 tahun"
        MORE_THAN_10 = "10+", "Lebih dari 10 tahun"

    # --- Core info -----------------------------------------------------
    title = models.CharField(max_length=200, db_index=True)
    position = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Broad role/category the vacancy falls under, e.g. Backend Developer",
    )
    company = models.ForeignKey(
        Company, on_delete=models.CASCADE, related_name="jobs", null=True, blank=True
    )
    employment_type = models.CharField(max_length=20, choices=EmploymentType.choices)
    required_candidates = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Number of candidates needed for this vacancy",
    )
    active_until = models.DateField(help_text="Vacancy accepts applications until this date")

    # --- Location --------------------------------------------------------
    location = models.CharField(max_length=150)
    is_remote = models.BooleanField(default=False)

    # --- Description -------------------------------------------------------
    description = models.TextField(help_text="Rich text / HTML job description")

    # --- Compensation ----------------------------------------------------
    salary_min = models.DecimalField(max_digits=12, decimal_places=2)
    salary_max = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    show_salary = models.BooleanField(
        default=False, help_text="Whether the salary range is publicly visible"
    )

    # --- Requirements ------------------------------------------------------
    minimum_experience = models.CharField(max_length=10, choices=Experience.choices)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["title"]),
            models.Index(fields=["position"]),
            models.Index(fields=["-created_at"]),
        ]

    def __str__(self):
        return self.title

    @property
    def is_active(self):
        return self.active_until >= timezone.localdate()
