from django.contrib.auth import get_user_model
from django.db import models

# Create your models here.

UserModel = get_user_model()

class Profile(models.Model):
    user = models.OneToOneField(UserModel, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(
        max_length=300,
        blank=True,
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
    )
    favorites = models.ManyToManyField(
        'posts.Post',
        related_name='favorited_by',
        blank=True,
    )

    def __str__(self):
        return f"{self.user.username}"