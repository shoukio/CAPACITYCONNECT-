from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from accounts.models import CustomUser, Department
from .forms import EmployeeForm


@login_required
def employee_list(request):
    if not request.user.is_admin():
        return redirect('dashboard_router')
    employees = CustomUser.objects.filter(role='EMPLOYEE').select_related('department')
    department = request.GET.get('department')
    search = request.GET.get('q')
    if department:
        employees = employees.filter(department_id=department)
    if search:
        employees = employees.filter(full_name__icontains=search)
    return render(request, 'admin/employees.html', {'employees': employees, 'departments': Department.objects.all()})


@login_required
def employee_create(request):
    if not request.user.is_admin():
        return redirect('dashboard_router')
    form = EmployeeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Employee created.')
        return redirect('employee_list')
    return render(request, 'admin/employee_form.html', {'form': form})


@login_required
def employee_edit(request, pk):
    if not request.user.is_admin():
        return redirect('dashboard_router')
    employee = get_object_or_404(CustomUser, pk=pk)
    form = EmployeeForm(request.POST or None, instance=employee)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Employee updated.')
        return redirect('employee_list')
    return render(request, 'admin/employee_form.html', {'form': form, 'employee': employee})


@login_required
def employee_delete(request, pk):
    if not request.user.is_admin():
        return redirect('dashboard_router')
    employee = get_object_or_404(CustomUser, pk=pk)
    if request.method == 'POST':
        employee.delete()
        messages.success(request, 'Employee deleted.')
        return redirect('employee_list')
    return render(request, 'admin/confirm_delete.html', {'object': employee})
