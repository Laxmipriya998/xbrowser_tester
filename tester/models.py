from django.db import models
from django.utils import timezone

BROWSER_CHOICES = (
    ('chrome', 'Chrome'),
    ('firefox', 'Firefox'),
)

class TestRun(models.Model):
    url = models.URLField()
    created_at = models.DateTimeField(default=timezone.now)
    browsers = models.CharField(max_length=255)  # comma separated list
    status = models.CharField(max_length=20, default='pending')  # pending/running/done/failed
    notes = models.TextField(blank=True, default='')

    def __str__(self):
        return f"Run {self.id} - {self.url} ({self.status})"

class TestResult(models.Model):
    run = models.ForeignKey(TestRun, on_delete=models.CASCADE, related_name='results')
    browser = models.CharField(max_length=20, choices=BROWSER_CHOICES)
    passed = models.BooleanField(default=False)
    screenshot = models.ImageField(upload_to='screenshots/', blank=True, null=True)
    log_path = models.CharField(max_length=500, blank=True)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Result {self.id} - {self.browser} - {self.passed}"
