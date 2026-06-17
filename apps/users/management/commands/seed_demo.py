from django.core.management.base import BaseCommand
from django.utils.text import slugify
from apps.users.models import User, Organization, OrganizationMember


DEMO_ORG_NAME = 'Western'
DEMO_ORG_SLUG = 'western'

DEMO_USERS = [
    {
        'email': 'demouser@gmail.com',
        'password': 'Demo@1234',
        'first_name': 'Demo',
        'last_name': 'User',
        'role': 'owner',
    },
    {
        'email': 'admin@western.com',
        'password': 'Admin@1234',
        'first_name': 'Admin',
        'last_name': 'Western',
        'role': 'admin',
    },
]


class Command(BaseCommand):
    help = 'Seed demo org and users for local development'

    def handle(self, *args, **options):
        self.stdout.write('Setting up demo organization...')
        org, org_created = Organization.objects.get_or_create(
            slug=DEMO_ORG_SLUG,
            defaults={
                'name': DEMO_ORG_NAME,
                'plan': 'enterprise',
                'is_active': True,
            },
        )
        if org_created:
            self.stdout.write(f'  + Created org: {org.name}')
        else:
            self.stdout.write(f'  ~ Org already exists: {org.name}')

        for user_data in DEMO_USERS:
            user, user_created = User.objects.get_or_create(
                email=user_data['email'],
                defaults={
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                    'is_active': True,
                },
            )
            if user_created:
                user.set_password(user_data['password'])
                user.save()
                self.stdout.write(f'  + Created user: {user.email}')
            else:
                self.stdout.write(f'  ~ User already exists: {user.email}')

            member, member_created = OrganizationMember.objects.get_or_create(
                organization=org,
                user=user,
                defaults={'role': user_data['role'], 'is_active': True},
            )
            if not member_created and not member.is_active:
                member.is_active = True
                member.role = user_data['role']
                member.save()
                self.stdout.write(f'  ~ Re-activated membership: {user.email}')
            elif member_created:
                self.stdout.write(f'  + Added {user.email} to {org.name} as {user_data["role"]}')

        self.stdout.write(self.style.SUCCESS('Demo seed complete.'))
