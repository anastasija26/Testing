from datetime import date
import os

from ckeditor.fields import RichTextField
from django.contrib.auth.models import User
from django.db import models
from django.dispatch import receiver
from django.core.exceptions import ValidationError


class Skill(models.Model):
    """Навык (фронтенд, бэкенд, тестирование и т. д.)."""
    
    name = models.CharField(
        max_length=50,
        verbose_name="Название навыка",
        unique=True,
    )
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Навык"
        verbose_name_plural = "Навыки"
        ordering = ("name",)


class EmployeeProfile(models.Model):
    """Профиль сотрудника, расширяющий стандартную модель User."""
    
    GENDER_CHOICES = [
        ("M", "Мужской"),
        ("F", "Женский"),
    ]
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="employee_profile",
        verbose_name="Пользователь",
    )
    first_name = models.CharField(
        max_length=30,
        verbose_name="Имя",
    )
    last_name = models.CharField(
        max_length=50,
        verbose_name="Фамилия",
    )
    patronymic = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name="Отчество",
    )
    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        verbose_name="Пол",
    )
    skills = models.ManyToManyField(
        Skill,
        through="EmployeeSkill",
        verbose_name="Навыки",
    )
    description = RichTextField(
        blank=True,
        null=True,
        verbose_name="Описание",
        help_text="WYSIWYG-редактор CKEditor для rich-текста.",
    )
    hired_at = models.DateField(
        "Дата приёма на работу",
        default=date.today,
        null=True,
        blank=True,
    )
    
    def __str__(self):
        if self.patronymic:
            return f"{self.last_name} {self.first_name} {self.patronymic}"
        return f"{self.last_name} {self.first_name}"
    
    @property
    def experience_days(self):
        """Стаж работы в компании в днях."""
        if not self.hired_at:
            return 0
        return (date.today() - self.hired_at).days
    
    class Meta:
        verbose_name = "Профиль сотрудника"
        verbose_name_plural = "Профили сотрудников"
        ordering = ("last_name", "first_name")


class EmployeeSkill(models.Model):
    """Связь сотрудника с навыком и уровень владения (1–10)."""
    
    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.CASCADE,
        related_name="employee_skills",
        verbose_name="Сотрудник",
    )
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name="employee_skills",
        verbose_name="Навык",
    )
    level = models.PositiveSmallIntegerField(
        verbose_name="Уровень освоения",
        help_text="От 1 до 10",
    )
    description = models.TextField(
        blank=True,
        null=True,
        verbose_name="Описание навыка",
    )
    
    def __str__(self):
        return f"{self.employee} — {self.skill} (уровень: {self.level})"
    
    class Meta:
        verbose_name = "Навык сотрудника"
        verbose_name_plural = "Навыки сотрудников"
        unique_together = ("employee", "skill")
        ordering = ("employee", "skill")


class EmployeeImage(models.Model):
    """Изображение из галереи сотрудника."""
    
    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name="Сотрудник",
    )
    image = models.ImageField(
        upload_to='employee_images/',
        verbose_name="Изображение",
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name="Порядковый номер",
        help_text="Порядок отображения изображения (чем меньше, тем раньше)",
    )
    
    def __str__(self):
        return f"Изображение {self.order} для {self.employee}"
    
    class Meta:
        verbose_name = "Изображение сотрудника"
        verbose_name_plural = "Изображения сотрудников"
        ordering = ("order",)


@receiver(models.signals.pre_delete, sender=EmployeeImage)
def delete_employee_image(sender, instance, **kwargs):
    """Удаление файла изображения при удалении записи из базы."""
    if instance.image:
        if os.path.isfile(instance.image.path):
            os.remove(instance.image.path)