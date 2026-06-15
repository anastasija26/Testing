from django.contrib import admin
from .models import Workplace

@admin.register(Workplace)
class WorkplaceAdmin(admin.ModelAdmin):
    list_display = ("desk_number", "employee", "hire_date", "experience_in_days")
    list_filter = ("hire_date",)
    search_fields = ("desk_number", "employee__last_name", "employee__first_name")
    readonly_fields = ("experience_in_days",)
    fieldsets = (
        (
            None,
            {
                "fields": ("desk_number", "employee"),
            },
        ),
        (
            "Дата приёма и стаж",
            {
                "fields": ("hire_date", "experience_in_days"),
            },
        ),
    )
