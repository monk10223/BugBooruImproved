import os

from PIL import Image, ImageOps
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

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        if self.avatar and os.path.exists(self.avatar.path):
            img_path = self.avatar.path
            with Image.open(img_path) as img:
                img = ImageOps.exif_transpose(img)
                img = ImageOps.fit(img, (256, 256), Image.Resampling.LANCZOS)
                img.save(img_path)

    def __str__(self):
        return f"{self.user.username}"
