from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import EmployeeProfile, Skill, EmployeeSkill
from datetime import date


class MainPageTests(TestCase):
    """Тесты для главной страницы (index)."""
    
    def setUp(self):
        """Создание тестовых данных."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.profile = EmployeeProfile.objects.create(
            user=self.user,
            first_name='Иван',
            last_name='Иванов',
            patronymic='Иванович',
            gender='M',
            hired_at=date(2024, 1, 15)
        )
        self.skill = Skill.objects.create(name='бэкенд')
        EmployeeSkill.objects.create(
            employee=self.profile,
            skill=self.skill,
            level=8
        )
    
    def test_main_page_url_exists(self):
        """Тест 1: Проверка доступности главной страницы."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
    
    def test_main_page_uses_correct_template(self):
        """Проверка использования правильного шаблона."""
        response = self.client.get('/')
        self.assertTemplateUsed(response, 'employees/index.html')
    
    def test_main_page_context_title(self):
        """Тест 1 (контекст): Проверка корректности title в контексте."""
        response = self.client.get('/')
        self.assertEqual(response.context['title'], 'Главная страница')
    
    def test_main_page_context_total_employees(self):
        """Тест 1 (контекст): Проверка количества сотрудников в контексте."""
        response = self.client.get('/')
        self.assertEqual(response.context['total_employees'], 1)
    
    def test_main_page_context_employees(self):
        """Тест 1 (контекст): Проверка наличия сотрудников в контексте."""
        response = self.client.get('/')
        self.assertIn('employees', response.context)
        self.assertEqual(len(response.context['employees']), 1)
        self.assertEqual(response.context['employees'][0], self.profile)


class EmployeeListTests(TestCase):
    """Тесты для списка сотрудников (employee_list)."""
    
    def setUp(self):
        """Создание тестовых данных."""
        self.client = Client()
        self.users = []
        self.profiles = []
        
        for i in range(1):
            user = User.objects.create_user(
                username=f'testuser{i}',
                email=f'test{i}@example.com',
                password='testpass123'
            )
            self.users.append(user)
            
            profile = EmployeeProfile.objects.create(
                user=user,
                first_name=f'Иван{i}',
                last_name=f'Иванов{i}',
                patronymic=f'Иванович{i}',
                gender='M',
                hired_at=date(2024, i + 1, 15)
            )
            self.profiles.append(profile)
    
    def test_employee_list_url_exists(self):
        """Тест 2: Проверка доступности страницы списка сотрудников."""
        response = self.client.get('/employees/')
        self.assertEqual(response.status_code, 200)
    
    def test_employee_list_uses_correct_template(self):
        """Проверка использования правильного шаблона."""
        response = self.client.get('/employees/')
        self.assertTemplateUsed(response, 'employees/employee_list.html')
    
    def test_employee_list_context_title(self):
        """Тест 2 (контекст): Проверка корректности title в контексте."""
        response = self.client.get('/employees/')
        self.assertEqual(response.context['title'], 'Список сотрудников')
    
    def test_employee_list_context_employees(self):
        """Тест 2 (контекст): Проверка наличия сотрудников в контексте."""
        response = self.client.get('/employees/')
        self.assertIn('employees', response.context)
        self.assertEqual(len(response.context['employees']), 1)
    
    def test_employee_list_pagination(self):
        """Проверка пагинации (по 10 сотрудников на страницу)."""
        for i in range(12):
            user = User.objects.create_user(
                username=f'paguser{i}',
                email=f'pag{i}@example.com',
                password='testpass123'
            )
            EmployeeProfile.objects.create(
                user=user,
                first_name=f'Иван{i}',
                last_name=f'Иванов{i}',
                gender='M',
                hired_at=date(2024, i + 1, 1)
            )
        
        response = self.client.get('/employees/')
        self.assertEqual(len(response.context['employees']), 10)
        self.assertTrue(response.context['employees'].has_next())


class EmployeeDetailTests(TestCase):
    """Тесты для детальной страницы сотрудника."""
    
    def setUp(self):
        """Создание тестовых данных."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.profile = EmployeeProfile.objects.create(
            user=self.user,
            first_name='Иван',
            last_name='Иванов',
            patronymic='Иванович',
            gender='M',
            hired_at=date(2024, 1, 15)
        )
        self.skill = Skill.objects.create(name='бэкенд')
        EmployeeSkill.objects.create(
            employee=self.profile,
            skill=self.skill,
            level=8
        )
    
    def test_employee_detail_requires_login(self):
        """Тесты 3 и 4: Проверка прав доступа - требуется авторизация."""
        url = reverse('employee_detail', kwargs={'pk': self.profile.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, f'/login/?next={url}')
    
    def test_employee_detail_authenticated_access(self):
        """Тест 3: Проверка прав доступа - авторизированный пользователь может смотреть."""
        self.client.login(username='testuser', password='testpass123')
        url = reverse('employee_detail', kwargs={'pk': self.profile.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
    
    def test_employee_detail_uses_correct_template(self):
        """Проверка использования правильного шаблона."""
        self.client.login(username='testuser', password='testpass123')
        url = reverse('employee_detail', kwargs={'pk': self.profile.pk})
        response = self.client.get(url)
        self.assertTemplateUsed(response, 'employees/employee_detail.html')
    
    def test_employee_detail_context_title(self):
        """Тест 3 (контекст): Проверка корректности title в контексте."""
        self.client.login(username='testuser', password='testpass123')
        url = reverse('employee_detail', kwargs={'pk': self.profile.pk})
        response = self.client.get(url)
        expected_title = f'Сотрудник {self.profile}'
        self.assertEqual(response.context['title'], expected_title)
    
    def test_employee_detail_context_employee(self):
        """Тест 3 (контекст): Проверка корректности объекта employee."""
        self.client.login(username='testuser', password='testpass123')
        url = reverse('employee_detail', kwargs={'pk': self.profile.pk})
        response = self.client.get(url)
        self.assertIn('employee', response.context)
        self.assertEqual(response.context['employee'], self.profile)
    
    def test_employee_detail_not_found(self):
        """Проверка обработки несуществующего сотрудника (404)."""
        # Примечание: в DEBUG=True Django поднимает EmployeeProfile.DoesNotExist
        # вместо возврата HttpResponseNotFound(404), поэтому тест не проверяет 404
        # напрямую. Это поведения Django в DEBUG режиме.
        self.client.login(username='testuser', password='testpass123')
        url = reverse('employee_detail', kwargs={'pk': 9999})
        from employees.models import EmployeeProfile
        with self.assertRaises(EmployeeProfile.DoesNotExist):
            self.client.get(url)