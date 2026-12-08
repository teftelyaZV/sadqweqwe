from django.contrib import messages
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import ExhibitFilterForm, ExhibitForm, TourForm
from .models import Exhibit, Exhibition, Tour


class HomeView(TemplateView):
    """Главная страница галереи."""

    template_name = 'gallery/index.html'


class ExhibitListView(ListView):
    """Каталог экспонатов с фильтрацией и пагинацией."""

    model = Exhibit
    template_name = 'gallery/exhibit_list.html'
    context_object_name = 'exhibits'
    paginate_by = 6

    def get_queryset(self):
        queryset = super().get_queryset().select_related('hall')

        q = self.request.GET.get('q', '').strip()
        hall = self.request.GET.get('hall', '').strip()
        year_from = self.request.GET.get('year_from', '').strip()
        year_to = self.request.GET.get('year_to', '').strip()

        if q:
            queryset = queryset.filter(
                Q(title__icontains=q) | Q(author__icontains=q)
            )
        if hall.isdigit():
            queryset = queryset.filter(hall_id=int(hall))
        if year_from.isdigit():
            queryset = queryset.filter(creation_year__gte=int(year_from))
        if year_to.isdigit():
            queryset = queryset.filter(creation_year__lte=int(year_to))
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = ExhibitFilterForm(self.request.GET or None)

        query_params = self.request.GET.copy()
        query_params.pop('page', None)
        query_string = query_params.urlencode()
        context['query_string'] = query_string
        context['query_suffix'] = f'&{query_string}' if query_string else ''
        return context


class ExhibitDetailView(DetailView):
    """Карточка экспоната."""

    model = Exhibit
    template_name = 'gallery/exhibit_detail.html'
    context_object_name = 'exhibit'

    def get_queryset(self):
        return super().get_queryset().select_related('hall')


class ExhibitCreateView(CreateView):
    """Добавление нового экспоната."""

    model = Exhibit
    form_class = ExhibitForm
    template_name = 'gallery/exhibit_form.html'
    success_url = reverse_lazy('gallery:exhibit_list')

    def form_valid(self, form):
        messages.success(self.request, 'Экспонат успешно добавлен в каталог.')
        return super().form_valid(form)


class ExhibitUpdateView(UpdateView):
    """Редактирование экспоната."""

    model = Exhibit
    form_class = ExhibitForm
    template_name = 'gallery/exhibit_form.html'
    success_url = reverse_lazy('gallery:exhibit_list')

    def form_valid(self, form):
        messages.success(self.request, 'Данные экспоната обновлены.')
        return super().form_valid(form)


class ExhibitDeleteView(DeleteView):
    """Удаление экспоната с подтверждением."""

    model = Exhibit
    template_name = 'gallery/exhibit_confirm_delete.html'
    success_url = reverse_lazy('gallery:exhibit_list')

    def form_valid(self, form):
        messages.success(self.request, 'Экспонат удалён из каталога.')
        return super().form_valid(form)


class ExhibitionListView(ListView):
    """Список выставок с фильтрацией по дате."""

    model = Exhibition
    template_name = 'gallery/exhibition_list.html'
    context_object_name = 'exhibitions'

    def get_queryset(self):
        queryset = super().get_queryset().prefetch_related('exhibits')
        date = self.request.GET.get('date', '').strip()
        if date:
            queryset = queryset.filter(
                start_date__lte=date, end_date__gte=date
            )
        return queryset


class TourCreateView(CreateView):
    """Запись группы на экскурсию."""

    model = Tour
    form_class = TourForm
    template_name = 'gallery/tour_form.html'
    success_url = reverse_lazy('gallery:exhibition_list')

    def form_valid(self, form):
        messages.success(self.request, 'Группа успешно записана на экскурсию.')
        return super().form_valid(form)
