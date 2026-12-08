"""Тесты приложения «Галерея»."""
from datetime import date, timedelta

from django.contrib.admin.sites import site
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .admin import ExhibitAdmin
from .models import Exhibit, Exhibition, Hall, Tour


class ModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.hall = Hall.objects.create(number='1', name='Основной зал', theme='Живопись')
        cls.exhibit = Exhibit.objects.create(
            title='Тестовый экспонат', author='Иванов', creation_year=1900,
            technique='Холст, масло', hall=cls.hall,
        )

    def test_str_methods(self):
        self.assertEqual(str(self.hall), 'Зал №1 — Основной зал')
        self.assertEqual(str(self.exhibit), 'Тестовый экспонат')

    def test_exhibit_ordering(self):
        Exhibit.objects.create(
            title='Алфавитно первый', author='Петров', technique='Бумага',
            hall=self.hall,
        )
        titles = list(Exhibit.objects.values_list('title', flat=True))
        self.assertEqual(titles, ['Алфавитно первый', 'Тестовый экспонат'])

    def test_exhibition_date_validation(self):
        exhibition = Exhibition(
            title='Некорректная выставка',
            start_date=date(2026, 5, 10),
            end_date=date(2026, 5, 1),
        )
        with self.assertRaises(ValidationError):
            exhibition.full_clean()

    def test_tour_cascade_delete(self):
        exhibition = Exhibition.objects.create(
            title='Выставка', start_date=date(2026, 1, 1), end_date=date(2026, 2, 1),
        )
        Tour.objects.create(
            exhibition=exhibition, tour_date=date(2026, 1, 15),
            tour_time='12:00', guide='Гид', group_name='Группа',
        )
        exhibition.delete()
        self.assertEqual(Tour.objects.count(), 0)


class ViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.hall1 = Hall.objects.create(number='1', name='Зал живописи', theme='Живопись')
        cls.hall2 = Hall.objects.create(number='2', name='Зал графики', theme='Графика')
        cls.exhibits = [
            Exhibit.objects.create(
                title=f'Экспонат {i}', author='Шишкин' if i % 2 else 'Репин',
                creation_year=1850 + i, technique='Холст, масло', hall=cls.hall1,
            )
            for i in range(1, 9)
        ]
        cls.exhibition = Exhibition.objects.create(
            title='Летняя выставка', start_date=date(2026, 6, 1),
            end_date=date(2026, 8, 31),
        )
        cls.exhibition.exhibits.set(cls.exhibits[:3])

    def test_home_page(self):
        response = self.client.get(reverse('gallery:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'городскую галерею')

    def test_exhibit_list_pagination(self):
        response = self.client.get(reverse('gallery:exhibit_list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['exhibits']), 6)
        self.assertTrue(response.context['is_paginated'])

    def test_exhibit_list_second_page(self):
        response = self.client.get(reverse('gallery:exhibit_list'), {'page': 2})
        self.assertEqual(len(response.context['exhibits']), 2)

    def test_filter_by_query(self):
        response = self.client.get(reverse('gallery:exhibit_list'), {'q': 'Репин'})
        self.assertEqual(len(response.context['exhibits']), 4)

    def test_filter_by_hall(self):
        Exhibit.objects.create(
            title='Гравюра', author='Автор', technique='Офорт', hall=self.hall2,
        )
        response = self.client.get(reverse('gallery:exhibit_list'), {'hall': self.hall2.pk})
        self.assertEqual(len(response.context['exhibits']), 1)

    def test_filter_by_year_range(self):
        response = self.client.get(
            reverse('gallery:exhibit_list'), {'year_from': 1853, 'year_to': 1855}
        )
        self.assertEqual(len(response.context['exhibits']), 3)

    def test_query_string_keeps_filters(self):
        response = self.client.get(
            reverse('gallery:exhibit_list'), {'q': 'Репин', 'page': 1}
        )
        self.assertEqual(response.context['query_string'], 'q=%D0%A0%D0%B5%D0%BF%D0%B8%D0%BD')

    def test_exhibit_detail(self):
        response = self.client.get(
            reverse('gallery:exhibit_detail', args=[self.exhibits[0].pk])
        )
        self.assertContains(response, self.exhibits[0].title)

    def test_exhibit_create(self):
        response = self.client.post(reverse('gallery:exhibit_create'), {
            'title': 'Новый экспонат', 'author': 'Сидоров', 'creation_year': 2000,
            'technique': 'Бумага', 'description': 'Описание', 'hall': self.hall1.pk,
        })
        self.assertRedirects(response, reverse('gallery:exhibit_list'))
        self.assertTrue(Exhibit.objects.filter(title='Новый экспонат').exists())

    def test_exhibit_create_future_year(self):
        response = self.client.post(reverse('gallery:exhibit_create'), {
            'title': 'Будущее', 'author': 'Сидоров', 'creation_year': 2100,
            'technique': 'Бумага', 'description': '', 'hall': self.hall1.pk,
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'не может быть в будущем')
        self.assertFalse(Exhibit.objects.filter(title='Будущее').exists())

    def test_exhibit_update(self):
        exhibit = self.exhibits[0]
        response = self.client.post(reverse('gallery:exhibit_update', args=[exhibit.pk]), {
            'title': 'Обновлённый', 'author': exhibit.author,
            'creation_year': exhibit.creation_year, 'technique': exhibit.technique,
            'description': '', 'hall': self.hall1.pk,
        })
        self.assertRedirects(response, reverse('gallery:exhibit_list'))
        exhibit.refresh_from_db()
        self.assertEqual(exhibit.title, 'Обновлённый')

    def test_exhibit_delete(self):
        exhibit = self.exhibits[0]
        response = self.client.post(reverse('gallery:exhibit_delete', args=[exhibit.pk]))
        self.assertRedirects(response, reverse('gallery:exhibit_list'))
        self.assertFalse(Exhibit.objects.filter(pk=exhibit.pk).exists())

    def test_exhibition_list_date_filter(self):
        response = self.client.get(reverse('gallery:exhibition_list'), {'date': '2026-07-01'})
        self.assertEqual(len(response.context['exhibitions']), 1)
        response = self.client.get(reverse('gallery:exhibition_list'), {'date': '2027-01-01'})
        self.assertEqual(len(response.context['exhibitions']), 0)

    def test_tour_create_valid(self):
        response = self.client.post(reverse('gallery:tour_create'), {
            'exhibition': self.exhibition.pk, 'tour_date': '2026-07-01',
            'tour_time': '12:00', 'guide': 'Гид', 'group_name': 'ИСП-21',
        })
        self.assertRedirects(response, reverse('gallery:exhibition_list'))
        self.assertEqual(Tour.objects.count(), 1)

    def test_tour_create_outside_exhibition_period(self):
        response = self.client.post(reverse('gallery:tour_create'), {
            'exhibition': self.exhibition.pk, 'tour_date': '2026-01-01',
            'tour_time': '12:00', 'guide': 'Гид', 'group_name': 'ИСП-21',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'должна попадать в период')
        self.assertEqual(Tour.objects.count(), 0)


class AdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(
            'admin', 'admin@example.com', 'admin12345'
        )
        cls.hall1 = Hall.objects.create(number='1', name='Первый зал', theme='Живопись')
        cls.hall2 = Hall.objects.create(number='2', name='Второй зал', theme='Графика')
        cls.exhibit = Exhibit.objects.create(
            title='Экспонат', author='Автор', technique='Масло', hall=cls.hall2,
        )

    def setUp(self):
        self.client.force_login(self.admin)

    def test_changelist_pages(self):
        for name in ('exhibit', 'exhibition', 'hall', 'tour'):
            with self.subTest(model=name):
                response = self.client.get(f'/admin/gallery/{name}/')
                self.assertEqual(response.status_code, 200)

    def test_exhibit_admin_settings(self):
        model_admin = site._registry[Exhibit]
        self.assertIsInstance(model_admin, ExhibitAdmin)
        self.assertIn('hall', model_admin.list_filter)
        self.assertIn('title', model_admin.search_fields)

    def test_move_to_first_hall_action(self):
        response = self.client.post('/admin/gallery/exhibit/', {
            'action': 'move_to_first_hall',
            'index': '0',
            '_selected_action': [str(self.exhibit.pk)],
        }, follow=True)
        self.assertContains(response, 'перенесены в зал №1')
        self.exhibit.refresh_from_db()
        self.assertEqual(self.exhibit.hall, self.hall1)
