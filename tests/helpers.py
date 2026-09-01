"""Shared test helpers for API tests."""
from apps.users.models import User, Organization, OrganizationMember


def create_user(email='test@example.com', password='Test@1234', first='Test', last='User'):
    return User.objects.create_user(email=email, password=password, first_name=first, last_name=last)


def create_org(name='Test Org'):
    slug = name.lower().replace(' ', '-')
    return Organization.objects.create(name=name, slug=slug)


def add_member(user, org, role='admin'):
    return OrganizationMember.objects.create(user=user, organization=org, role=role, is_active=True)


def setup_user_org(email='user@example.com', password='Test@1234', org_name='Test Org'):
    """Create a user, org, and membership. Returns (user, org)."""
    user = create_user(email, password)
    org = create_org(org_name)
    add_member(user, org)
    return user, org


def get_tokens(client, email, password='Test@1234'):
    """Login and return (access_token, refresh_token)."""
    res = client.post('/api/v1/auth/login/', {'email': email, 'password': password})
    # API returns nested: {'user': {...}, 'tokens': {'access': ..., 'refresh': ...}}
    tokens = res.data.get('tokens', res.data)
    return tokens.get('access'), tokens.get('refresh')


def authenticate(client, email, password='Test@1234'):
    """Set client credentials from login. Returns access token."""
    access, _ = get_tokens(client, email, password)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
    return access
