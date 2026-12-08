from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Jobs, EmployeeData
from .auth import SubjectBackend
from django.core.exceptions import ValidationError

class SecurityTests(TestCase):
    def test_anonymous_routes(self):
        for name, args in [('employee_list', []), ('add_employee', []), ('edit_employee', [1]), ('delete_employee', [1]), ('view_employee', [1]), ('job_list', []), ('add_job', []), ('edit_job', [1]), ('delete_job', [1]), ('view_job', [1]), ('get_announcements', [])]:
            self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 302)
    def test_authenticated_pages(self):
        self.client.force_login(get_user_model().objects.create_user('demo'))
        session = self.client.session
        session['oidc_id_token_expiration'] = 4102444800
        session.save()
        for name in ['employee_list', 'job_list', 'get_announcements', 'add_employee', 'add_job']:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)
        self.assertEqual(self.client.get(reverse('sign_out')).status_code, 405)
        self.assertEqual(self.client.post(reverse('sign_out')).status_code, 302)
        self.assertEqual(self.client.get('/').status_code, 302)
    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(get_user_model().objects.create_user('csrf'))
        session = client.session
        session['oidc_id_token_expiration'] = 4102444800
        session.save()
        self.assertEqual(client.post(reverse('sign_out')).status_code, 403)
        self.assertEqual(client.post(reverse('add_job'), {'descen':'x','descar':'y'}).status_code, 403)
    def test_subject_identity(self):
        backend = SubjectBackend()
        first = backend.create_user({'sub':'first','email':'same@example.com'})
        second = backend.create_user({'sub':'second','email':'same@example.com'})
        self.assertNotEqual(first.pk, second.pk)
        self.assertFalse(first.has_usable_password())
        self.assertEqual(backend.filter_users_by_claims({'sub':'first','email':'changed@example.com'}).get(), first)
    def test_referenced_job(self):
        job = Jobs.objects.create(descen='Demo', descar='Demo')
        EmployeeData.objects.create(fullname='Synthetic employee', jobid=job)
        with self.assertRaises(ValidationError):
            job.delete()
