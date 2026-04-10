from django.db import models


class ParsedResume(models.Model):
    """Model to store parsed and normalized resume data."""

    EXPERIENCE_LEVEL_CHOICES = [
        ('Fresher', 'Fresher'),
        ('Junior', 'Junior'),
        ('Mid', 'Mid'),
        ('Senior', 'Senior'),
    ]

    name = models.CharField(max_length=255, null=True, blank=True)
    education = models.CharField(max_length=500, null=True, blank=True)
    location = models.CharField(max_length=500, null=True, blank=True)
    skills = models.JSONField(default=list, blank=True)
    experience_years = models.CharField(max_length=50, default='0')
    experience_level = models.CharField(
        max_length=20,
        choices=EXPERIENCE_LEVEL_CHOICES,
        default='Fresher'
    )
    raw_input = models.TextField(help_text="Original unprocessed input text")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Parsed Resume'
        verbose_name_plural = 'Parsed Resumes'

    def __str__(self):
        return self.name or f"Resume #{self.pk}"

    def to_dict(self):
        """Convert model instance to dictionary for API responses."""
        return {
            'id': self.pk,
            'name': self.name,
            'education': self.education,
            'location': self.location,
            'skills': self.skills,
            'experience': {
                'years': self.experience_years,
                'experience_level': self.experience_level,
            },
            'raw_input': self.raw_input,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }
