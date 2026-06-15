# Employees and Workplaces (Django)

Django-проект для управления сотрудниками и их рабочими местами с галереей изображений.

## Описание проекта

Проект реализует систему учёта сотрудников компании с расширенным профилем, включая:
- Навыки с уровнем владения (от 1 до 10)
- Галерея изображений для каждого сотрудника
- Рабочие места с автоматическим подсчётом стажа
- WYSIWYG-редактор CKEditor для описания
- Публичные страницы с карточками сотрудников
- Подробная карточка сотрудника (доступна только авторизованным пользователям)
- **Валидатор**: разработчики и тестировщики не могут сидеть за соседними столами

## Основные возможности

| Возможность | Описание |
|------------|----------|
| Профили сотрудников | Имя, фамилия, отчество, пол, описание, дата приёма |
| Навыки | Множественная связь с уровнем владения 1–10 |
| Галерея изображений | Несколько фото на сотрудника с порядковым номером |
| Рабочие места | Учёт столов и автоматический подсчёт стажа в днях |
| CKEditor | Rich-text редактор для поля «Описание» |
| Публичные страницы | Главная (4 последних), список (пагинация 10), детальная |
| Авторизация | Подробная карточка доступна только авторизованным |
| Валидация | Разработчики и тестировщики не могут сидеть рядом |
| Оптимизация | `select_related()` + `prefetch_related()` |

## Структура проекта

```text
myproject/
├── manage.py
├── README.md
├── requirements.txt
├── .gitignore
├── myproject/              # Настройки Django
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── employees/              # Приложение «Сотрудники»
│   ├── __init__.py
│   ├── models.py           # Skill, EmployeeProfile, EmployeeSkill, EmployeeImage
│   ├── views.py            # index, employee_list, EmployeeDetailView
│   ├── urls.py
│   ├── admin.py
│   ├── apps.py
│   ├── tests.py            # MainPageTests, EmployeeListTests, EmployeeDetailTests
│   └── migrations/
├── workplaces/             # Приложение «Рабочие места»
│   ├── __init__.py
│   ├── models.py           # Workplace
│   ├── admin.py
│   ├── apps.py
│   ├── tests.py            # ValidatorTests
│   └── migrations/
├── templates/              # Шаблоны на уровне проекта
│   ├── base.html
│   ├── employees/
│   │   ├── index.html
│   │   ├── employee_list.html
│   │   ├── employee_detail.html
│   │   └── _employee_card.html
│   └── registration/
│       └── login.html
├── static/                 # Статические файлы
│   └── css/
│       └── style.css
└── media/                  # Медиафайлы (изображения)
    └── employee_images/
```

### 1. Установка зависимостей

```bash
# Создайте виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/macOS
# или
venv\Scripts\activate     # Windows

# Установите зависимости
pip install django ckeditor django-cleanup
```

### 2. Настройка базы данных

```bash
# Примените миграции
python manage.py makemigrations employees workplaces
python manage.py migrate

# Создайте суперпользователя
python manage.py createsuperuser
```

### 3. Запуск сервера

```bash
python manage.py runserver
```

Сервер запустится на `http://127.0.0.1:8000/`


## Тестирование

### Запуск тестов

```bash
# Все тесты
python manage.py test

# Тесты employees
python manage.py test employees

# Тесты workplaces
python manage.py test workplaces

# С подробным выводом
python manage.py test --verbose
```

### Структура тестов

#### employees/tests.py

| Класс тестов | Описание |
|--------------|----------|
| `MainPageTests` | Тесты главной страницы (доступ + контекст) |
| `EmployeeListTests` | Тесты списка сотрудников (доступ + контекст) |
| `EmployeeDetailTests` | Тесты прав доступа к детальной странице |

#### workplaces/tests.py

| Класс тестов | Описание |
|--------------|----------|
| `ValidatorTests` | Тест валидатора соседних столов |


## Зависимости

```python
# requirements.txt
django>=4.2
ckeditor
django-cleanup
```

## Код-стайл

Код соответствует:
- PEP8 (Python Enhancement Proposal 8)
- Django coding style

### Форматирование (black/isort)

```bash
pip install black isort
black .
isort .
```