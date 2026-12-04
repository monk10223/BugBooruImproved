from django import template

register = template.Library()


@register.filter
def compact_number(value):
    try:
        num = int(value)
    except (TypeError, ValueError):
        return value

    for threshold, suffix in ((1_000_000, 'M'), (1_000, 'k')):
        if abs(num) >= threshold:
            return f'{num / threshold:.1f}'.rstrip('0').rstrip('.') + suffix
    return str(num)