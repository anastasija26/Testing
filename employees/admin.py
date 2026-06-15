from django.contrib import admin

from .models import EmployeeProfile, EmployeeSkill, Skill, EmployeeImage


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    ordering = ("name",)


class EmployeeSkillInline(admin.TabularInline):
    model = EmployeeSkill
    extra = 1
    fields = ("skill", "level", "description")


class EmployeeImageInline(admin.TabularInline):
    model = EmployeeImage
    extra = 1
    fields = ("image", "order")
    verbose_name = "Изображение"
    verbose_name_plural = "Изображения"


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "patronymic", "gender")
    list_filter = ("gender",)
    search_fields = (
        "first_name",
        "last_name",
        "patronymic",
        "user__username",
        "user__email",
    )
    inlines = [EmployeeSkillInline, EmployeeImageInline]
    fieldsets = (
        (
            None,
            {
                "fields": ("user", "gender"),
            },
        ),
        (
            "Личные данные",
            {
                "fields": ("first_name", "last_name", "patronymic"),
            },
        ),
        (
            "Дополнительно",
            {
                "fields": ("description",),
                "classes": ("collapse",),
            },
        ),
    )


@admin.register(EmployeeSkill)
class EmployeeSkillAdmin(admin.ModelAdmin):
    list_display = ("employee", "skill", "level")
    list_filter = ("skill", "level")
    search_fields = ("employee__last_name", "employee__first_name", "skill__name")
    ordering = ("employee", "skill")


@admin.register(EmployeeImage)
class EmployeeImageAdmin(admin.ModelAdmin):
    list_display = ("employee", "order", "image")
    list_filter = ("employee",)
    ordering = ("employee", "order")
