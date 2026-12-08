from datetime import date

from django import template

from gallery.models import Exhibit, Exhibition

register = template.Library()


@register.simple_tag
def total_exhibits():
    """Возвращает общее количество экспонатов в фонде."""
    return Exhibit.objects.count()


@register.simple_tag
def total_exhibitions():
    """Возвращает количество выставок."""
    return Exhibition.objects.count()


@register.inclusion_tag('gallery/tags/upcoming_exhibitions.html')
def show_upcoming_exhibitions(count=3):
    """Выводит ближайшие выставки (включающий тег)."""
    exhibitions = (
        Exhibition.objects
        .filter(end_date__gte=date.today())
        .order_by('start_date')[:count]
    )
    return {'exhibitions': exhibitions}


@register.filter
def century(value):
    """Преобразует год в номер века: 1889 -> «XIX век»."""
    try:
        year = int(value)
        number = (year - 1) // 100 + 1
        return f'{number} век'
    except (TypeError, ValueError):
        return 'Век неизвестен'
