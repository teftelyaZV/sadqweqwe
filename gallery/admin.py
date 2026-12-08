from django.contrib import admin, messages

from .models import Exhibit as ExhibitModel
from .models import Exhibition, Hall, Tour


@admin.action(description='Перенести выбранные экспонаты в первый зал')
def move_to_first_hall(modeladmin, request, queryset):
    first_hall = Hall.objects.order_by('number').first()
    if not first_hall:
        modeladmin.message_user(
            request, 'В галерее нет ни одного зала.', messages.WARNING
        )
        return
    updated = queryset.update(hall=first_hall)
    modeladmin.message_user(
        request,
        f'Экспонаты перенесены в зал №{first_hall.number}: {updated} шт.',
        messages.SUCCESS,
    )


@admin.register(ExhibitModel)
class ExhibitAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'author', 'creation_year', 'hall', 'created_at')
    list_filter = ('hall', 'technique', 'creation_year', 'created_at')
    search_fields = ('title', 'author', 'description')
    ordering = ('title',)
    list_select_related = ('hall',)
    readonly_fields = ('id', 'created_at')
    actions = [move_to_first_hall]

    fieldsets = (
        ('Основная информация', {
            'fields': ('id', 'title', 'author', 'creation_year'),
        }),
        ('Описание и размещение', {
            'fields': ('technique', 'description', 'hall'),
        }),
        ('Служебная информация', {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )


@admin.register(Exhibition)
class ExhibitionAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_date', 'end_date')
    list_filter = ('start_date', 'end_date')
    search_fields = ('title',)
    autocomplete_fields = ('exhibits',)
    date_hierarchy = 'start_date'


@admin.register(Hall)
class HallAdmin(admin.ModelAdmin):
    list_display = ('number', 'name', 'theme')
    search_fields = ('number', 'name', 'theme')
    ordering = ('number',)


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ('exhibition', 'tour_date', 'tour_time', 'guide', 'group_name')
    list_filter = ('tour_date', 'exhibition')
    search_fields = ('guide', 'group_name')
    list_select_related = ('exhibition',)
    autocomplete_fields = ('exhibition',)
