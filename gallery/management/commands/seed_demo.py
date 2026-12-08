"""Демонстрационные данные для проверки работы приложения."""
from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from gallery.models import Exhibit, Exhibition, Hall, Tour


HALLS = [
    {'number': '1', 'name': 'Зал древнерусского искусства', 'theme': 'Иконопись и фрески'},
    {'number': '2', 'name': 'Зал классической живописи', 'theme': 'Живопись XVIII–XIX веков'},
    {'number': '3', 'name': 'Зал современного искусства', 'theme': 'Искусство XX–XXI веков'},
]

EXHIBITS = [
    ('Троица', 'Андрей Рублёв', 1425, 'Темпера, дерево', 1,
     'Одна из самых известных русских икон, храмовая икона Троицкого собора.'),
    ('Владимирская Богоматерь', 'Неизвестный мастер', 1130, 'Темпера, дерево', 1,
     'Чудотворная икона, одна из главных святынь Русской церкви.'),
    ('Портрет неизвестной в белом платье', 'Фёдор Рокотов', 1780, 'Холст, масло', 2,
     'Парадный портрет второй половины XVIII века.'),
    ('Всадница', 'Карл Брюллов', 1832, 'Холст, масло', 2,
     'Парадный конный портрет, одна из вершин русского романтизма.'),
    ('Утро в сосновом лесу', 'Иван Шишкин', 1889, 'Холст, масло', 2,
     'Пейзаж с медведями, созданный совместно с Константином Савицким.'),
    ('Чёрный квадрат', 'Казимир Малевич', 1915, 'Холст, масло', 3,
     'Программная работа супрематизма.'),
    ('Купание красного коня', 'Кузьма Петров-Водкин', 1912, 'Холст, масло', 3,
     'Одно из ключевых произведений русского символизма.'),
    ('Над городом', 'Марк Шагал', 1918, 'Холст, масло', 3,
     'Лирическая композиция с парящими над Витебском фигурами.'),
]

EXHIBITIONS = [
    ('Русская икона XV–XVI веков', -60, -10, ['Троица', 'Владимирская Богоматерь']),
    ('Русский портрет XVIII–XIX веков', -30, 20, ['Портрет неизвестной в белом платье', 'Всадница']),
    ('Искусство XX века', -20, 45, ['Чёрный квадрат', 'Купание красного коня', 'Над городом']),
]


class Command(BaseCommand):
    help = 'Заполняет базу демонстрационными данными'

    def handle(self, *args, **options):
        if Hall.objects.exists():
            self.stdout.write(self.style.WARNING('База уже содержит данные, пропуск.'))
        else:
            self.create_demo_data()

        self.create_admin()

    def create_demo_data(self):
        halls = {}
        for item in HALLS:
            hall = Hall.objects.create(**item)
            halls[item['number']] = hall

        exhibits = {}
        for title, author, year, technique, hall_number, description in EXHIBITS:
            exhibit = Exhibit.objects.create(
                title=title,
                author=author,
                creation_year=year,
                technique=technique,
                description=description,
                hall=halls[str(hall_number)],
            )
            exhibits[title] = exhibit

        today = date.today()
        for title, start_offset, end_offset, titles in EXHIBITIONS:
            exhibition = Exhibition.objects.create(
                title=title,
                start_date=today + timedelta(days=start_offset),
                end_date=today + timedelta(days=end_offset),
            )
            exhibition.exhibits.set([exhibits[t] for t in titles])

            Tour.objects.create(
                exhibition=exhibition,
                tour_date=today + timedelta(days=start_offset + 1),
                tour_time=time(12, 0),
                guide='Экскурсовод галереи',
                group_name='Группа ИСП-21',
            )

        self.stdout.write(self.style.SUCCESS(
            f'Создано: залов — {Hall.objects.count()}, '
            f'экспонатов — {Exhibit.objects.count()}, '
            f'выставок — {Exhibition.objects.count()}, '
            f'экскурсий — {Tour.objects.count()}.'
        ))

    def create_admin(self):
        User = get_user_model()
        if User.objects.filter(username='admin').exists():
            return
        User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin12345',
        )
        self.stdout.write(self.style.SUCCESS(
            'Создан администратор: логин admin, пароль admin12345.'
        ))
