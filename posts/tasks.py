from datetime import timedelta
from io import BytesIO

from PIL import Image
from celery import shared_task
from django.conf import settings
from django.core.files.base import ContentFile
from django.utils import timezone

from posts.models import Post, Report


@shared_task
def generate_thumbnail(post_id):
    post = Post.objects.filter(pk=post_id).first()
    if post is None or post.thumbnail:
        return

    img = Image.open(post.image.path).convert('RGB')
    img.thumbnail((300, 300))

    buffer = BytesIO()
    img.save(buffer, 'JPEG')
    post.thumbnail.save(f'{post.pk}.jpg', ContentFile(buffer.getvalue()))


@shared_task
def purge_resolved_reports():
    cutoff = timezone.now() - timedelta(days=settings.REPORT_RETENTION_DAYS)
    deleted, _ = Report.objects.filter(is_resolved=True, created_at__lt=cutoff).delete()
    return deleted