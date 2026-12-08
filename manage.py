#!/usr/bin/env python
"""Точка входа для управления Django-проектом «Музей / Галерея»."""
import os
import sys


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'museum.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Не удалось импортировать Django. Убедитесь, что он установлен "
            "и доступен в PYTHONPATH, а виртуальное окружение активировано."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
