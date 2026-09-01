from rest_framework.test import APITestCase
from rest_framework import status
from .helpers import create_user, setup_user_org, get_tokens, authenticate


class AuthRegisterTests(APITestCase):
    def test_register_success(self):
        res = self.client.post('/api/v1/auth/register/', {
            'email': 'new@example.com', 'password': 'New@1234',
            'first_name': 'New', 'last_name': 'User',
        })
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        tokens = res.data.get('tokens', res.data)
        self.assertIn('access', tokens)

    def test_register_duplicate_email(self):
        create_user('dup@example.com')
        res = self.client.post('/api/v1/auth/register/', {
            'email': 'dup@example.com', 'password': 'New@1234',
            'first_name': 'X', 'last_name': 'Y',
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_missing_password(self):
        res = self.client.post('/api/v1/auth/register/', {'email': 'a@b.com'})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)


class AuthLoginTests(APITestCase):
    def setUp(self):
        self.user = create_user()

    def test_login_success(self):
        res = self.client.post('/api/v1/auth/login/', {
            'email': 'test@example.com', 'password': 'Test@1234',
        })
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        tokens = res.data.get('tokens', res.data)
        self.assertIn('access', tokens)
        self.assertIn('refresh', tokens)

    def test_login_wrong_password(self):
        res = self.client.post('/api/v1/auth/login/', {
            'email': 'test@example.com', 'password': 'WrongPass',
        })
        self.assertIn(res.status_code, [status.HTTP_400_BAD_REQUEST, status.HTTP_401_UNAUTHORIZED])

    def test_login_unknown_email(self):
        res = self.client.post('/api/v1/auth/login/', {
            'email': 'nobody@example.com', 'password': 'Test@1234',
        })
        self.assertIn(res.status_code, [status.HTTP_400_BAD_REQUEST, status.HTTP_401_UNAUTHORIZED])


class AuthTokenRefreshTests(APITestCase):
    def setUp(self):
        self.user = create_user()
        self.access, self.refresh = get_tokens(self.client, 'test@example.com')

    def test_refresh_returns_new_access(self):
        res = self.client.post('/api/v1/auth/token/refresh/', {'refresh': self.refresh})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn('access', res.data)

    def test_refresh_with_invalid_token(self):
        res = self.client.post('/api/v1/auth/token/refresh/', {'refresh': 'bad.token.here'})
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_protected_endpoint_without_token_returns_401(self):
        res = self.client.get('/api/v1/itsm/tickets/')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_protected_endpoint_with_valid_token(self):
        user, org = setup_user_org('toktest@example.com', org_name='Token Org')
        authenticate(self.client, 'toktest@example.com')
        res = self.client.get('/api/v1/itsm/tickets/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
