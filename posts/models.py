from django.db import models

from accounts.models import Profile


# Create your models here.
class Post(models.Model):
    image = models.ImageField(
        upload_to='posts/originals/',
    )
    thumbnail = models.ImageField(
        upload_to='posts/thumbnails/',
        blank=True,
        null=True,
    )
    author = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name='posts',
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    tags = models.ManyToManyField(
        'tags.Tag',
        related_name='posts'
    )

    def __str__(self):
        return f"Post {self.pk} by {self.author.user.username}"


class Report(models.Model):
    REASON_CHOICES = [
        ('spam', 'Spam'),
        ('duplicate', 'Duplicate'),
        ('inappropriate', 'Inappropriate'),
        ('other', 'Other'),
    ]

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='reports',
    )
    reporter = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name='reports',
    )
    reason = models.CharField(
        max_length=20,
        choices=REASON_CHOICES,
    )
    details = models.TextField(
        max_length=200,
        blank=True,
    )
    is_resolved = models.BooleanField(
        default=False,
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return f"Report {self.pk} on Post {self.post.pk}"