from datetime import date

from django.core.exceptions import ValidationError
from django.db import models

from employees.models import EmployeeProfile, Skill


def validate_no_adjacent_dev_tester(instance):
    """
    Валидатор: разработчики (бэкенд/фронтенд/fullstack) и тестировщики
    не могут сидеть за соседними столами.
    """
    if not instance.employee:
        return
    
    # Определяем навыки разработчиков и тестировщиков
    dev_skills = Skill.objects.filter(
        name__in=["бэкенд", "фронтенд", "fullstack", "backend", "frontend"]
    )
    tester_skills = Skill.objects.filter(
        name__in=["тестирование", "tester", "testing"]
    )
    
    # Определяем, кто наш сотрудник
    is_dev = instance.employee.skills.filter(id__in=dev_skills.values("id")).exists()
    is_tester = instance.employee.skills.filter(id__in=tester_skills.values("id")).exists()
    
    if not (is_dev or is_tester):
        return  # Если не разработчик и не тестировщик — пропускаем
    
    # Получаем номер стола
    try:
        current_table = int(instance.desk_number)
    except ValueError:
        return  # Если номер не число — пропускаем
    
    # Соседние столы
    adjacent_tables = [current_table - 1, current_table + 1]
    
    # Проверяем соседей
    adjacent_dev = EmployeeProfile.objects.filter(
        workplace__desk_number__in=adjacent_tables,
        skills__in=dev_skills
    ).distinct().exists()
    
    adjacent_tester = EmployeeProfile.objects.filter(
        workplace__desk_number__in=adjacent_tables,
        skills__in=tester_skills
    ).distinct().exists()
    
    # Если садим разработчика рядом с тестировщиками или наоборот
    if (is_dev and adjacent_tester) or (is_tester and adjacent_dev):
        raise ValidationError(
            "Разработчики и тестировщики не могут сидеть за соседними столами."
        )


class Workplace(models.Model):
    """Рабочее место сотрудника."""
    
    desk_number = models.CharField(
        max_length=10,
        unique=True,
        verbose_name="Номер стола",
    )
    employee = models.OneToOneField(
        EmployeeProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="workplace",
        verbose_name="Сотрудник",
    )
    hire_date = models.DateField(
        default=date.today,
        verbose_name="Дата приёма на работу",
    )
    
    @property
    def experience_in_days(self) -> int:
        """Стаж работы в днях."""
        today = date.today()
        hire = self.hire_date
        return (today - hire).days
    
    def clean(self):
        """Валидация при админке."""
        super().clean()
        if self.employee:
            validate_no_adjacent_dev_tester(self)
    
    def save(self, *args, **kwargs):
        """Обязательная валидация при сохранении."""
        self.clean()  # Валидация перед сохранением
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Стол {self.desk_number}"
    
    class Meta:
        verbose_name = "Рабочее место"
        verbose_name_plural = "Рабочие места"
        ordering = ("desk_number",)