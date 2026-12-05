from django.core.validators import MinLengthValidator, MaxLengthValidator
from django.db import models

from accounts.models import Profile
from comments.validators import validate_no_links
from posts.models import Post


# Create your models here.
class Comment(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    text = models.TextField(
        max_length=200,
        validators=[
            MinLengthValidator(2, message='Comment must contain at least 2 characters.'),
            MaxLengthValidator(200, message='Comment cannot exceed 200 characters.'),
            validate_no_links,
        ],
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
