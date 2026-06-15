from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from .models import Workplace
from employees.models import EmployeeProfile, Skill, EmployeeSkill
from datetime import date


class ValidatorTests(TestCase):
    """Тесты для валидатора запрета соседних столов разработчиков и тестировщиков."""
    
    def setUp(self):
        """Создание тестовых данных."""
        # Создание навыков разработчиков и тестировщиков
        self.backend_skill = Skill.objects.create(name='бэкенд')
        self.frontend_skill = Skill.objects.create(name='фронтенд')
        self.tester_skill = Skill.objects.create(name='тестирование')
        
        # Создание пользователя-разработчика
        self.dev_user = User.objects.create_user(
            username='dev_user',
            email='dev@example.com',
            password='testpass123'
        )
        self.dev_profile = EmployeeProfile.objects.create(
            user=self.dev_user,
            first_name='Разработчик',
            last_name='Разработчиков',
            gender='M',
            hired_at=date(2024, 1, 15)
        )
        EmployeeSkill.objects.create(
            employee=self.dev_profile,
            skill=self.backend_skill,
            level=9
        )
        EmployeeSkill.objects.create(
            employee=self.dev_profile,
            skill=self.frontend_skill,
            level=8
        )
        
        # Создание пользователя-тестировщика
        self.tester_user = User.objects.create_user(
            username='tester_user',
            email='tester@example.com',
            password='testpass123'
        )
        self.tester_profile = EmployeeProfile.objects.create(
            user=self.tester_user,
            first_name='Тестировщик',
            last_name='Тестировщиков',
            gender='F',
            hired_at=date(2024, 2, 15)
        )
        EmployeeSkill.objects.create(
            employee=self.tester_profile,
            skill=self.tester_skill,
            level=7
        )
        
        # Создание рабочего места для разработчика
        self.dev_workplace = Workplace.objects.create(
            desk_number='10',
            employee=self.dev_profile,
            hire_date=date(2024, 1, 15)
        )
    
    def test_validator_prevents_dev_tester_adjacent(self):
        """Тест 5: Валидатор запрещает разработчику и тестировщику сидеть за соседними столами."""
        # Пытаемся создать рабочее место для тестировщика за соседним столом (11)
        tester_workplace = Workplace(
            desk_number='11',  # Соседний со столом 10
            employee=self.tester_profile,
            hire_date=date(2024, 2, 15)
        )
        
        # Должна подняться ValidationError при вызове clean()
        with self.assertRaises(ValidationError) as context:
            tester_workplace.clean()
        
        self.assertIn(
            'Разработчики и тестировщики не могут сидеть за соседними столами',
            str(context.exception)
        )
    
    def test_validator_allows_dev_dev_adjacent(self):
        """Валидатор разрешает двум разработчикам сидеть за соседними столами."""
        # Создание второго разработчика
        dev2_user = User.objects.create_user(
            username='dev2_user',
            email='dev2@example.com',
            password='testpass123'
        )
        dev2_profile = EmployeeProfile.objects.create(
            user=dev2_user,
            first_name='Разработчик2',
            last_name='Разработчиков2',
            gender='M',
            hired_at=date(2024, 3, 15)
        )
        EmployeeSkill.objects.create(
            employee=dev2_profile,
            skill=self.backend_skill,
            level=8
        )
        
        dev2_workplace = Workplace.objects.create(
            desk_number='11',  # Соседний со столом 10
            employee=dev2_profile,
            hire_date=date(2024, 3, 15)
        )
        
        self.assertEqual(dev2_workplace.desk_number, '11')
    
    def test_validator_allows_tester_tester_adjacent(self):
        """Валидатор разрешает двум тестировщикам сидеть за соседними столами."""
        self.dev_workplace.delete()
        
        tester2_user = User.objects.create_user(
            username='tester2_user',
            email='tester2@example.com',
            password='testpass123'
        )
        tester2_profile = EmployeeProfile.objects.create(
            user=tester2_user,
            first_name='Тестировщик2',
            last_name='Тестировщиков2',
            gender='F',
            hired_at=date(2024, 3, 15)
        )
        EmployeeSkill.objects.create(
            employee=tester2_profile,
            skill=self.tester_skill,
            level=6
        )
        
        # Создаём первого тестировщика за столом 10
        tester2_workplace = Workplace.objects.create(
            desk_number='10',
            employee=tester2_profile,
            hire_date=date(2024, 3, 15)
        )
        
        # Создаём второго тестировщика за соседним столом 11
        tester3_user = User.objects.create_user(
            username='tester3_user',
            email='tester3@example.com',
            password='testpass123'
        )
        tester3_profile = EmployeeProfile.objects.create(
            user=tester3_user,
            first_name='Тестировщик3',
            last_name='Тестировщиков3',
            gender='F',
            hired_at=date(2024, 4, 15)
        )
        EmployeeSkill.objects.create(
            employee=tester3_profile,
            skill=self.tester_skill,
            level=5
        )
        
        tester3_workplace = Workplace.objects.create(
            desk_number='11',  # Соседний со столом 10
            employee=tester3_profile,
            hire_date=date(2024, 4, 15)
        )
        
        self.assertEqual(tester3_workplace.desk_number, '11')
    
    def test_validator_allows_non_dev_tester_adjacent(self):
        """Валидатор разрешает сотруднику без навыков dev/tester сидеть рядом."""
        self.dev_workplace.delete()
        
        other_user = User.objects.create_user(
            username='other_user',
            email='other@example.com',
            password='testpass123'
        )
        other_profile = EmployeeProfile.objects.create(
            user=other_user,
            first_name='Другой',
            last_name='Другов',
            gender='M',
            hired_at=date(2024, 3, 15)
        )
        # Не добавляем навыки dev/tester
        
        other_workplace = Workplace.objects.create(
            desk_number='10',
            employee=other_profile,
            hire_date=date(2024, 3, 15)
        )
        
        self.assertEqual(other_workplace.desk_number, '10')
    
    def test_validator_tester_before_dev(self):
        """Тест 5: Валидатор работает когда тестировщик создан раньше разработчика."""
        tester_workplace = Workplace.objects.create(
            desk_number='20',
            employee=self.tester_profile,
            hire_date=date(2024, 2, 15)
        )
        
        new_dev = Workplace(
            desk_number='21',  # Соседний со столом 20
            employee=self.dev_profile,
            hire_date=date(2024, 1, 15)
        )
        
        with self.assertRaises(ValidationError) as context:
            new_dev.clean()
        
        self.assertIn(
            'Разработчики и тестировщики не могут сидеть за соседними столами',
            str(context.exception)
        )