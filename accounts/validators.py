from django.core.exceptions import ValidationError


def validate_avatar_size(image):
    max_size_mb = 5
    if image.size > max_size_mb * 1024 * 1024:
        raise ValidationError(f'Avatar image must be smaller than {max_size_mb} MB.')