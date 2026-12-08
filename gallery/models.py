from django.db import models
from django.core.exceptions import ValidationError


class Hall(models.Model):
    """Зал галереи, в котором размещаются экспонаты."""

    number = models.CharField('Номер зала', max_length=20, unique=True)
    name = models.CharField('Название', max_length=150)
    theme = models.CharField('Тематика', max_length=150)

    class Meta:
        verbose_name = 'Зал'
        verbose_name_plural = 'Залы'
        ordering = ['number']

    def __str__(self):
        return f'Зал №{self.number} — {self.name}'


class Exhibit(models.Model):
    """Экспонат музейного фонда."""

    title = models.CharField('Название', max_length=200)
    author = models.CharField('Автор', max_length=150)
    creation_year = models.IntegerField('Год создания', null=True, blank=True)
    technique = models.CharField('Техника исполнения', max_length=100)
    description = models.TextField('Описание', blank=True)
    hall = models.ForeignKey(
        Hall,
        on_delete=models.PROTECT,
        related_name='exhibits',
        verbose_name='Зал',
    )
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Экспонат'
        verbose_name_plural = 'Экспонаты'
        ordering = ['title']

    def __str__(self):
        return self.title


class Exhibition(models.Model):
    """Выставка, объединяющая несколько экспонатов."""

    title = models.CharField('Название', max_length=200)
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата окончания')
    exhibits = models.ManyToManyField(
        Exhibit,
        blank=True,
        related_name='exhibitions',
        verbose_name='Экспонаты',
    )

    class Meta:
        verbose_name = 'Выставка'
        verbose_name_plural = 'Выставки'
        ordering = ['-start_date']

    def __str__(self):
        return self.title

    def clean(self):
        """Проверяет, что дата окончания не раньше даты начала."""
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({
                'end_date': 'Дата окончания не может быть раньше даты начала.'
            })


class Tour(models.Model):
    """Экскурсия по выставке."""

    exhibition = models.ForeignKey(
        Exhibition,
        on_delete=models.CASCADE,
        related_name='tours',
        verbose_name='Выставка',
    )
    tour_date = models.DateField('Дата экскурсии')
    tour_time = models.TimeField('Время начала')
    guide = models.CharField('Гид', max_length=150)
    group_name = models.CharField('Группа', max_length=100)

    class Meta:
        verbose_name = 'Экскурсия'
        verbose_name_plural = 'Экскурсии'
        ordering = ['tour_date', 'tour_time']

    def __str__(self):
        return f'{self.exhibition} — {self.tour_date:%d.%m.%Y}'
