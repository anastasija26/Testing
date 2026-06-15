from django.urls import path
from .views import index, employee_list, EmployeeDetailView


urlpatterns = [
    path('', index, name='index'),
    path('employees/', employee_list, name='employee_list'),
    path('employees/<int:pk>/', EmployeeDetailView.as_view(), name='employee_detail'),
]