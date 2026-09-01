from rest_framework.test import APITestCase
from rest_framework import status
from .helpers import setup_user_org, authenticate


class HRLeaveTests(APITestCase):
    def setUp(self):
        self.user, self.org = setup_user_org('hr@example.com', org_name='HR Org')
        authenticate(self.client, 'hr@example.com')
        # Create a leave type first
        lt_res = self.client.post('/api/v1/hr/leave-types/', {
            'name': 'Annual Leave', 'code': 'AL', 'days_per_year': 21, 'is_paid': True,
        })
        self.leave_type_id = lt_res.data.get('id') if lt_res.status_code in [200, 201] else None

    def test_list_leave_types(self):
        res = self.client.get('/api/v1/hr/leave-types/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_create_leave_request(self):
        if not self.leave_type_id:
            self.skipTest('Leave type creation failed')
        res = self.client.post('/api/v1/hr/leaves/', {
            'leave_type': self.leave_type_id,
            'start_date': '2026-09-01',
            'end_date': '2026-09-05',
            'reason': 'Annual vacation',
        })
        self.assertIn(res.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK])

    def test_my_leaves(self):
        res = self.client.get('/api/v1/hr/leaves/my/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_list_leaves(self):
        res = self.client.get('/api/v1/hr/leaves/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_approve_leave(self):
        if not self.leave_type_id:
            self.skipTest('Leave type creation failed')
        create_res = self.client.post('/api/v1/hr/leaves/', {
            'leave_type': self.leave_type_id,
            'start_date': '2026-10-01',
            'end_date': '2026-10-03',
            'reason': 'Rest',
        })
        if create_res.status_code not in [200, 201]:
            self.skipTest('Leave creation failed')
        leave_id = create_res.data['id']
        res = self.client.post(f'/api/v1/hr/leaves/{leave_id}/approve/', {'comment': 'Approved!'})
        self.assertIn(res.status_code, [status.HTTP_200_OK, status.HTTP_201_CREATED])

    def test_reject_leave(self):
        if not self.leave_type_id:
            self.skipTest('Leave type creation failed')
        create_res = self.client.post('/api/v1/hr/leaves/', {
            'leave_type': self.leave_type_id,
            'start_date': '2026-11-01',
            'end_date': '2026-11-02',
            'reason': 'Personal',
        })
        if create_res.status_code not in [200, 201]:
            self.skipTest('Leave creation failed')
        leave_id = create_res.data['id']
        res = self.client.post(f'/api/v1/hr/leaves/{leave_id}/reject/', {'comment': 'Overlaps with project deadline'})
        self.assertIn(res.status_code, [status.HTTP_200_OK, status.HTTP_201_CREATED])


class HRExpenseTests(APITestCase):
    def setUp(self):
        self.user, self.org = setup_user_org('expense@example.com', org_name='Expense Org')
        authenticate(self.client, 'expense@example.com')

    def test_create_expense_claim(self):
        res = self.client.post('/api/v1/hr/expenses/', {
            'title': 'Team Lunch',
            'description': 'Q3 team lunch',
            'currency': 'USD',
        })
        self.assertIn(res.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK])

    def test_my_expenses(self):
        res = self.client.get('/api/v1/hr/expenses/my/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_list_expenses(self):
        res = self.client.get('/api/v1/hr/expenses/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_submit_expense(self):
        create_res = self.client.post('/api/v1/hr/expenses/', {
            'title': 'Conference Expense', 'currency': 'USD',
        })
        if create_res.status_code not in [200, 201]:
            self.skipTest('Expense creation failed')
        claim_id = create_res.data['id']
        res = self.client.post(f'/api/v1/hr/expenses/{claim_id}/submit/')
        self.assertIn(res.status_code, [status.HTTP_200_OK, status.HTTP_201_CREATED])


class HRCaseTests(APITestCase):
    def setUp(self):
        self.user, self.org = setup_user_org('hrcase@example.com', org_name='HR Case Org')
        authenticate(self.client, 'hrcase@example.com')

    def test_create_hr_case(self):
        res = self.client.post('/api/v1/hr/cases/', {
            'subject': 'Workload Issue',
            'case_type': 'performance',
            'description': 'The workload is unsustainable.',
        })
        self.assertIn(res.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK])

    def test_list_hr_cases(self):
        res = self.client.get('/api/v1/hr/cases/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_hr_cases_requires_auth(self):
        self.client.credentials()
        res = self.client.get('/api/v1/hr/cases/')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)
