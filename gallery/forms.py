from django import forms

from .models import Exhibit, Hall, Tour


class ExhibitFilterForm(forms.Form):
    """Форма фильтрации каталога экспонатов (передаётся методом GET)."""

    q = forms.CharField(
        label='Поиск',
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Название или автор...'}),
    )
    hall = forms.ModelChoiceField(
        label='Зал',
        queryset=Hall.objects.all(),
        required=False,
        empty_label='Все залы',
    )
    year_from = forms.IntegerField(
        label='Год от',
        required=False,
        widget=forms.NumberInput(attrs={'placeholder': '1800'}),
    )
    year_to = forms.IntegerField(
        label='Год до',
        required=False,
        widget=forms.NumberInput(attrs={'placeholder': '2026'}),
    )


class ExhibitForm(forms.ModelForm):
    """Форма создания и редактирования экспоната."""

    class Meta:
        model = Exhibit
        fields = ['title', 'author', 'creation_year', 'technique', 'description', 'hall']
        labels = {
            'title': 'Название экспоната',
            'author': 'Автор',
            'creation_year': 'Год создания',
            'technique': 'Техника исполнения',
            'description': 'Описание',
            'hall': 'Зал размещения',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'creation_year': forms.NumberInput(attrs={'placeholder': 'Например, 1889'}),
        }

    def clean_creation_year(self):
        year = self.cleaned_data.get('creation_year')
        if year is not None and year > 2026:
            raise forms.ValidationError(
                'Год создания не может быть в будущем (больше 2026).'
            )
        return year


class TourForm(forms.ModelForm):
    """Форма записи группы на экскурсию с кросс-полевой проверкой."""

    class Meta:
        model = Tour
        fields = ['exhibition', 'tour_date', 'tour_time', 'guide', 'group_name']
        labels = {
            'exhibition': 'Выставка',
            'tour_date': 'Дата экскурсии',
            'tour_time': 'Время начала',
            'guide': 'Гид',
            'group_name': 'Название группы',
        }
        widgets = {
            'tour_date': forms.DateInput(attrs={'type': 'date'}),
            'tour_time': forms.TimeInput(attrs={'type': 'time'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        exhibition = cleaned_data.get('exhibition')
        tour_date = cleaned_data.get('tour_date')

        if exhibition and tour_date:
            if not (exhibition.start_date <= tour_date <= exhibition.end_date):
                raise forms.ValidationError(
                    'Дата экскурсии должна попадать в период проведения выставки '
                    f'({exhibition.start_date:%d.%m.%Y} — {exhibition.end_date:%d.%m.%Y}).'
                )
        return cleaned_data
