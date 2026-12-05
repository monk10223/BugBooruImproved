import re

from django.core.exceptions import ValidationError

LINK_PATTERN = re.compile(
    r'(https?://|www\.|[a-zA-Z0-9-]+\.(com|net|org|io|gg|xyz|ru|bg|co|me|info|biz)\b)',
    re.IGNORECASE,
)


def validate_no_links(value):
    if LINK_PATTERN.search(value):
        raise ValidationError('Links and URLs are not allowed in comments.')