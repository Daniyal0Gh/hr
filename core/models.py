from django.db import models


class Organization(models.Model):
    name = models.CharField(max_length=150)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class OrgAdmin(models.Model):
    org = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='admins')
    username = models.CharField(max_length=50, unique=True)
    password_hash = models.CharField(max_length=255)
    display_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.username} ({self.org.name})"


class RespondentUser(models.Model):
    org = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='users')
    username = models.CharField(max_length=50, unique=True)
    password_hash = models.CharField(max_length=255)
    display_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.username} ({self.org.name})"


class Question(models.Model):
    org = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.text[:50]


class Submission(models.Model):
    user = models.ForeignKey(RespondentUser, on_delete=models.CASCADE, related_name='submissions')
    submission_date = models.DateField()
    answers = models.JSONField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'submission_date')

    def __str__(self):
        return f"{self.user.username} — {self.submission_date}"


class Setting(models.Model):
    """کلید/مقدار ساده — فقط برای نگهداری رمز مدیر کل استفاده می‌شود."""
    name = models.CharField(max_length=50, primary_key=True)
    value = models.TextField()
