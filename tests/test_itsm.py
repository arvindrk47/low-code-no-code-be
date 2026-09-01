from rest_framework.test import APITestCase
from rest_framework import status
from apps.itsm.models import Category, Ticket
from .helpers import setup_user_org, authenticate


class TicketCRUDTests(APITestCase):
    def setUp(self):
        self.user, self.org = setup_user_org('itsm@example.com', org_name='ITSM Org')
        authenticate(self.client, 'itsm@example.com')
        Category.objects.create(organization=self.org, name='IT', created_by=self.user)

    def test_create_ticket(self):
        res = self.client.post('/api/v1/itsm/tickets/', {
            'title': 'Test Ticket', 'description': 'Issue',
            'type': 'incident', 'priority': 'medium',
        })
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data['title'], 'Test Ticket')
        self.assertIn('ticket_number', res.data)

    def test_list_tickets(self):
        Ticket.objects.create(organization=self.org, title='Existing', type='incident', priority='low', status='open', submitter=self.user)
        res = self.client.get('/api/v1/itsm/tickets/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.data if isinstance(res.data, list) else res.data.get('results', [])
        self.assertGreaterEqual(len(data), 1)

    def test_get_ticket_detail(self):
        ticket = Ticket.objects.create(organization=self.org, title='Detail', type='incident', priority='high', status='open', submitter=self.user)
        res = self.client.get(f'/api/v1/itsm/tickets/{ticket.id}/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['title'], 'Detail')

    def test_update_ticket_status(self):
        ticket = Ticket.objects.create(organization=self.org, title='Update', type='incident', priority='high', status='open', submitter=self.user)
        res = self.client.patch(f'/api/v1/itsm/tickets/{ticket.id}/', {'status': 'in_progress'})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['status'], 'in_progress')

    def test_soft_delete_ticket(self):
        ticket = Ticket.objects.create(organization=self.org, title='Delete', type='incident', priority='low', status='open', submitter=self.user)
        res = self.client.delete(f'/api/v1/itsm/tickets/{ticket.id}/')
        self.assertIn(res.status_code, [status.HTTP_204_NO_CONTENT, status.HTTP_200_OK])
        ticket.refresh_from_db()
        self.assertTrue(ticket.is_deleted)

    def test_all_priority_values_accepted(self):
        for p in ['critical', 'high', 'medium', 'low']:
            res = self.client.post('/api/v1/itsm/tickets/', {'title': f'P={p}', 'type': 'incident', 'priority': p})
            self.assertEqual(res.status_code, status.HTTP_201_CREATED, f'Failed for priority: {p}')

    def test_my_tickets_endpoint(self):
        res = self.client.get('/api/v1/itsm/tickets/my/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_filter_by_status(self):
        Ticket.objects.create(organization=self.org, title='Open', type='incident', priority='low', status='open', submitter=self.user)
        Ticket.objects.create(organization=self.org, title='Resolved', type='incident', priority='low', status='resolved', submitter=self.user)
        res = self.client.get('/api/v1/itsm/tickets/?status=open')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.data if isinstance(res.data, list) else res.data.get('results', [])
        for t in data:
            self.assertEqual(t['status'], 'open')


class TicketCommentTests(APITestCase):
    def setUp(self):
        self.user, self.org = setup_user_org('comment@example.com', org_name='Comment Org')
        authenticate(self.client, 'comment@example.com')
        self.ticket = Ticket.objects.create(organization=self.org, title='Comment Test', type='incident', priority='low', status='open', submitter=self.user)

    def test_add_comment(self):
        res = self.client.post(f'/api/v1/itsm/tickets/{self.ticket.id}/comments/', {'content': 'Test comment'})
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data['content'], 'Test comment')

    def test_list_comments(self):
        res = self.client.get(f'/api/v1/itsm/tickets/{self.ticket.id}/comments/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_unauthenticated_request_rejected(self):
        self.client.credentials()
        res = self.client.get('/api/v1/itsm/tickets/')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
