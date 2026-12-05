import os

from PIL import Image, ImageOps
from django.contrib.auth import get_user_model
from django.core.validators import MaxLengthValidator
from django.db import models

from accounts.validators import validate_avatar_size

# Create your models here.

UserModel = get_user_model()

class Profile(models.Model):
    user = models.OneToOneField(UserModel, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(
        max_length=300,
        blank=True,
        validators=[MaxLengthValidator(300, message='Bio cannot exceed 300 characters.')],
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        validators=[validate_avatar_size]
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

    @property
    def is_admin(self):
        return (
                self.user.is_staff
                or self.user.is_superuser
                or self.user.groups.filter(name='Admins').exists()
        )

    def __str__(self):
        return f"{self.user.username}"
