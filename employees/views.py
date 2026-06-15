from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView
from django.core.paginator import Paginator

from .models import EmployeeProfile, EmployeeSkill, EmployeeImage


def index(request):
    """Главная страница с описанием проекта и карточками сотрудников."""
    
    # Общее количество сотрудников
    total_employees = EmployeeProfile.objects.count()
    
    # Последние 4 по дате приёма (оптимизированный запрос)
    employees = (
        EmployeeProfile.objects.select_related("user")
        .prefetch_related("employee_skills", "employee_skills__skill", "images")
        .order_by("-hired_at")[:4]
    )
    
    context = {
        'employees': employees,
        'title': 'Главная страница',
        'total_employees': total_employees,
    }
    return render(request, 'employees/index.html', context)


def employee_list(request):
    """Список всех сотрудников с пагинацией по 10."""
    
    all_employees = (
        EmployeeProfile.objects.select_related("user")
        .prefetch_related("employee_skills", "employee_skills__skill", "images")
        .order_by("-hired_at")
    )
    
    paginator = Paginator(all_employees, 10)
    page_number = request.GET.get("page")
    employees = paginator.get_page(page_number)
    
    context = {
        'employees': employees,
        'title': 'Список сотрудников',
    }
    return render(request, 'employees/employee_list.html', context)


class EmployeeDetailView(LoginRequiredMixin, DetailView):
    """Подробная карточка сотрудника (только для авторизованных)."""
    model = EmployeeProfile
    template_name = 'employees/employee_detail.html'
    context_object_name = 'employee'
    
    def get_object(self):
        """Оптимизированный запрос с select_related и prefetch_related."""
        return (
            EmployeeProfile.objects.select_related("user", "workplace")
            .prefetch_related(
                "employee_skills", 
                "employee_skills__skill", 
                "images"
            )
            .get(pk=self.kwargs["pk"])
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Сотрудник {self.object}'
        return context