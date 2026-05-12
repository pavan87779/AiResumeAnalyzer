from django.db import models
from django.contrib.auth.models import User

class Resume(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=255)

    resume_file = models.FileField(
        upload_to='resumes/'
    )

    extracted_text = models.TextField(
        blank=True,
        null=True
    )

    skills = models.TextField(
        blank=True,
        null=True
    )

    ats_score = models.IntegerField(
        default=0
    )

    suggestions = models.TextField(
        blank=True,
        null=True
    )

    job_description = models.TextField(
        blank=True,
        null=True
    )

    match_score = models.IntegerField(
        default=0
    )

    missing_skills = models.TextField(
        blank=True,
        null=True
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return self.title