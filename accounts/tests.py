from django.test import TestCase
from django.urls import reverse

from .models import CustomUser


class EmployeeAdminTests(TestCase):
    def setUp(self):
        self.admin = CustomUser.objects.create_superuser(
            username='employee-admin',
            email='admin@example.com',
            password='AdminPassword@123',
        )
        self.client.force_login(self.admin)

    def test_employee_can_be_created_in_django_admin(self):
        response = self.client.post(
            reverse('admin:accounts_customuser_add'),
            {
                'username': 'admin-created-employee',
                'password1': 'Unique-Employee-Password-913!',
                'password2': 'Unique-Employee-Password-913!',
                'email': 'employee@example.com',
                'full_name': 'Admin Created Employee',
                'role': CustomUser.Role.EMPLOYEE,
                'department': '',
                'designation': 'Analyst',
                'phone': '',
            },
        )

        self.assertEqual(response.status_code, 302)
        employee = CustomUser.objects.get(username='admin-created-employee')
        self.assertEqual(employee.role, CustomUser.Role.EMPLOYEE)
        self.assertEqual(employee.full_name, 'Admin Created Employee')
        self.assertTrue(employee.check_password('Unique-Employee-Password-913!'))
