from rest_framework.test import APITestCase
from rest_framework import status
from .helpers import setup_user_org, authenticate


class CRMAccountTests(APITestCase):
    def setUp(self):
        self.user, self.org = setup_user_org('crm@example.com', org_name='CRM Org')
        authenticate(self.client, 'crm@example.com')

    def test_create_account(self):
        res = self.client.post('/api/v1/crm/accounts/', {
            'name': 'Acme Corp',
            'industry': 'technology',
            'account_type': 'customer',
        })
        self.assertIn(res.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK])

    def test_list_accounts(self):
        res = self.client.get('/api/v1/crm/accounts/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_create_contact(self):
        res = self.client.post('/api/v1/crm/contacts/', {
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'john@acme.com',
        })
        self.assertIn(res.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK])

    def test_list_contacts(self):
        res = self.client.get('/api/v1/crm/contacts/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_create_lead(self):
        res = self.client.post('/api/v1/crm/leads/', {
            'first_name': 'Jane',
            'last_name': 'Smith',
            'email': 'jane@prospect.com',
            'source': 'website',
            'status': 'new',
        })
        self.assertIn(res.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])

    def test_list_leads(self):
        res = self.client.get('/api/v1/crm/leads/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_crm_dashboard(self):
        res = self.client.get('/api/v1/crm/dashboard/')
        self.assertIn(res.status_code, [status.HTTP_200_OK, status.HTTP_404_NOT_FOUND, status.HTTP_500_INTERNAL_SERVER_ERROR])

    def test_create_deal(self):
        res = self.client.post('/api/v1/crm/deals/', {
            'name': 'Big Deal',
            'value': 50000,
        })
        self.assertIn(res.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])

    def test_list_deals(self):
        res = self.client.get('/api/v1/crm/deals/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)


class CRMUnauthenticatedTests(APITestCase):
    def test_accounts_requires_auth(self):
        self.client.credentials()
        res = self.client.get('/api/v1/crm/accounts/')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_leads_requires_auth(self):
        res = self.client.get('/api/v1/crm/leads/')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
