from django.db import models

from accounts.models import Profile
from posts.models import Post


# Create your models here.
class Comment(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    text = models.TextField(
        max_length=200
    )
    author = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name='comments',
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"Comment {self.pk} by {self.author.user.username}"
