from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from apps.companies.models import Company
from apps.jobs.models import Job


SAMPLE_DESCRIPTION = """
<h2>Job Description</h2>
<p>As a {position}, you will be joining the Product &amp; Engineering team in
building impactful products for Dicoding users.</p>
<h2>Responsibilities</h2>
<ul>
  <li>Collaborate with designers and other stakeholders in analyzing problems and solutions to be built.</li>
  <li>Develop and manage the dicoding.com platform.</li>
  <li>Write well-designed, easy-to-tests, efficient, and clean code.</li>
</ul>
<h2>Requirements</h2>
<ul>
  <li>Proficiency in Git and Unix-based systems.</li>
  <li>Good knowledge of web technologies.</li>
  <li>Having a growth mindset and high curiosity.</li>
</ul>
""".strip()

SAMPLE_JOBS = [
    {
        "title": "Product Engineer",
        "position": "Product Engineer",
        "employment_type": Job.EmploymentType.FULL_TIME,
        "required_candidates": 1,
        "location": "Bandung",
        "is_remote": False,
        "salary_min": 8000000,
        "salary_max": 15000000,
        "show_salary": False,
        "minimum_experience": Job.Experience.ONE_TO_THREE,
    },
    {
        "title": "Android Developer",
        "position": "Android Developer",
        "employment_type": Job.EmploymentType.FULL_TIME,
        "required_candidates": 2,
        "location": "Bandung",
        "is_remote": False,
        "salary_min": 10000000,
        "salary_max": 18000000,
        "show_salary": True,
        "minimum_experience": Job.Experience.FOUR_TO_FIVE,
    },
    {
        "title": "iOS Developer",
        "position": "iOS Developer",
        "employment_type": Job.EmploymentType.FULL_TIME,
        "required_candidates": 1,
        "location": "Bandung",
        "is_remote": False,
        "salary_min": 9000000,
        "salary_max": 16000000,
        "show_salary": True,
        "minimum_experience": Job.Experience.ONE_TO_THREE,
    },
    {
        "title": "Code Reviewer",
        "position": "Code Reviewer",
        "employment_type": Job.EmploymentType.FULL_TIME,
        "required_candidates": 1,
        "location": "Bandung",
        "is_remote": True,
        "salary_min": 6000000,
        "salary_max": None,
        "show_salary": False,
        "minimum_experience": Job.Experience.LESS_THAN_1,
    },
]


class Command(BaseCommand):
    help = "Seed the database with sample company + job vacancy data matching the Figma mockups."

    def add_arguments(self, parser):
        parser.add_argument(
            "--flush",
            action="store_true",
            help="Delete existing jobs/companies before seeding.",
        )

    def handle(self, *args, **options):
        if options["flush"]:
            Job.objects.all().delete()
            Company.objects.all().delete()
            self.stdout.write(self.style.WARNING("Cleared existing jobs and companies."))

        company, created = Company.objects.get_or_create(
            name="Dicoding Indonesia",
            defaults={
                "sector": "Technology",
                "location": "Bandung",
                "employee_count": Company.EmployeeCount.SIZE_50_100,
                "website": "https://dicoding.com",
                "description": "Dicoding Jobs menghubungkan industri dengan talenta yang tepat.",
            },
        )
        self.stdout.write(
            self.style.SUCCESS(f"{'Created' if created else 'Found'} company: {company.name}")
        )

        active_until = timezone.localdate() + timedelta(days=30)
        created_count = 0

        for job_data in SAMPLE_JOBS:
            _, was_created = Job.objects.get_or_create(
                title=job_data["title"],
                company=company,
                defaults={
                    **job_data,
                    "company": company,
                    "active_until": active_until,
                    "description": SAMPLE_DESCRIPTION.format(position=job_data["position"]),
                },
            )
            if was_created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f"Seeded {created_count} job vacancies."))
        self.stdout.write(self.style.SUCCESS("Done."))
