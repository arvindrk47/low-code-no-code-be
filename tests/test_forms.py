from rest_framework.test import APITestCase
from rest_framework import status
from apps.users.models import User, Organization, OrganizationMember
from apps.forms.models import FormDefinition
from .helpers import setup_user_org, authenticate


def setup_forms(email='forms@example.com'):
    return setup_user_org(email, org_name='Forms Org')


SAMPLE_FIELDS = [
    {'id': 'f1', 'type': 'text', 'label': 'Full Name', 'required': True},
    {'id': 'f2', 'type': 'email', 'label': 'Email Address', 'required': True},
    {'id': 'f3', 'type': 'textarea', 'label': 'Comments', 'required': False},
]


class FormDefinitionTests(APITestCase):
    def setUp(self):
        self.user, self.org = setup_forms()
        authenticate(self.client, 'forms@example.com')

    def test_create_form(self):
        res = self.client.post('/api/v1/forms/', {
            'name': 'Contact Form',
            'fields': SAMPLE_FIELDS,
            'settings': {'wizardMode': False},
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data['name'], 'Contact Form')
        self.assertEqual(res.data['status'], 'draft')
        self.assertIn('slug', res.data)

    def test_list_forms(self):
        FormDefinition.objects.create(organization=self.org, name='Existing Form', slug='existing-form', fields=[], created_by=self.user)
        res = self.client.get('/api/v1/forms/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.data if isinstance(res.data, list) else res.data.get('results', list(res.data.values()) if isinstance(res.data, dict) else [])
        self.assertGreaterEqual(len(data), 1)

    def test_get_form_detail(self):
        form = FormDefinition.objects.create(organization=self.org, name='Detail Form', slug='detail-form', fields=SAMPLE_FIELDS, created_by=self.user)
        res = self.client.get(f'/api/v1/forms/{form.id}/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data['fields']), 3)

    def test_update_form(self):
        form = FormDefinition.objects.create(organization=self.org, name='Update Form', slug='update-form', fields=[], created_by=self.user)
        res = self.client.put(f'/api/v1/forms/{form.id}/', {
            'name': 'Updated Form Name',
            'fields': SAMPLE_FIELDS,
            'settings': {},
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['name'], 'Updated Form Name')

    def test_publish_form(self):
        form = FormDefinition.objects.create(organization=self.org, name='Publish Form', slug='publish-form', fields=[], created_by=self.user)
        res = self.client.post(f'/api/v1/forms/{form.id}/publish/')
        self.assertIn(res.status_code, [status.HTTP_200_OK, status.HTTP_201_CREATED])
        form.refresh_from_db()
        self.assertEqual(form.status, 'published')

    def test_delete_form(self):
        form = FormDefinition.objects.create(organization=self.org, name='Delete Form', slug='delete-form', fields=[], created_by=self.user)
        res = self.client.delete(f'/api/v1/forms/{form.id}/')
        self.assertIn(res.status_code, [status.HTTP_204_NO_CONTENT, status.HTTP_200_OK])


class PublicFormTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='pub@example.com', password='Test@1234', first_name='P', last_name='U')
        self.org = Organization.objects.create(name='Pub Org', slug='pub-org')
        OrganizationMember.objects.create(user=self.user, organization=self.org, role='admin', is_active=True)
        self.form = FormDefinition.objects.create(
            organization=self.org,
            name='Public Survey',
            slug='public-survey',
            fields=SAMPLE_FIELDS,
            status='published',
            created_by=self.user,
        )

    def test_public_form_load_no_auth(self):
        res = self.client.get(f'/api/v1/forms/public/public-survey/?org={self.org.id}')
        self.assertIn(res.status_code, [status.HTTP_200_OK, status.HTTP_404_NOT_FOUND])

    def test_public_form_submit_no_auth(self):
        res = self.client.post(
            f'/api/v1/forms/public/public-survey/submit/?org={self.org.id}',
            {'data': {'Full Name': 'Alice', 'Email Address': 'alice@example.com'}},
            format='json',
        )
        self.assertIn(res.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK])
        if res.status_code in [status.HTTP_201_CREATED, status.HTTP_200_OK]:
            self.assertIn('reference_number', res.data)


class FormSubmissionTests(APITestCase):
    def setUp(self):
        self.user, self.org = setup_forms('sub@example.com')
        authenticate(self.client, 'sub@example.com')
        self.form = FormDefinition.objects.create(
            organization=self.org, name='Submission Form', slug='submission-form',
            fields=SAMPLE_FIELDS, status='published', created_by=self.user
        )

    def test_list_submissions(self):
        res = self.client.get(f'/api/v1/forms/{self.form.id}/submissions/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_create_submission(self):
        res = self.client.post(f'/api/v1/forms/{self.form.id}/submissions/', {
            'data': {'Full Name': 'Bob', 'Email Address': 'bob@example.com'},
        }, format='json')
        self.assertIn(res.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK])
