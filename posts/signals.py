from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from posts.models import Post
from posts.tasks import generate_thumbnail


@receiver(post_save, sender=Post)
def queue_thumbnail(sender, instance, created, **kwargs):
    if created:
        transaction.on_commit(lambda: generate_thumbnail.delay(instance.pk))