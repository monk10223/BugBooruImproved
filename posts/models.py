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