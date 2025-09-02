import django_filters
from django.db import models
from .models import Employee, Department


class EmployeeFilter(django_filters.FilterSet):
    department = django_filters.ModelChoiceFilter(queryset=Department.objects.all())
    is_active = django_filters.BooleanFilter()
    hire_date_after = django_filters.DateFilter(field_name="hire_date", lookup_expr="gte")
    hire_date_before = django_filters.DateFilter(field_name="hire_date", lookup_expr="lte")
    search = django_filters.CharFilter(method="filter_search")

    def filter_search(self, queryset, name, value):
        return queryset.filter(
            models.Q(first_name__icontains=value)
            | models.Q(last_name__icontains=value)
            | models.Q(email__icontains=value)
        )

    class Meta:
        model = Employee
        fields = ["department", "is_active"]
