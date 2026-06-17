from django.core.management.base import BaseCommand
from apps.users.models import Permission, Role, RolePermission

PERMISSIONS = [
    {'module': 'users', 'action': 'view', 'codename': 'users.view', 'name': 'View Users'},
    {'module': 'users', 'action': 'create', 'codename': 'users.create', 'name': 'Create Users'},
    {'module': 'users', 'action': 'edit', 'codename': 'users.edit', 'name': 'Edit Users'},
    {'module': 'users', 'action': 'delete', 'codename': 'users.delete', 'name': 'Delete Users'},
    {'module': 'users', 'action': 'manage', 'codename': 'users.manage', 'name': 'Manage Users'},
    {'module': 'organizations', 'action': 'view', 'codename': 'organizations.view', 'name': 'View Organizations'},
    {'module': 'organizations', 'action': 'create', 'codename': 'organizations.create', 'name': 'Create Organizations'},
    {'module': 'organizations', 'action': 'edit', 'codename': 'organizations.edit', 'name': 'Edit Organizations'},
    {'module': 'organizations', 'action': 'delete', 'codename': 'organizations.delete', 'name': 'Delete Organizations'},
    {'module': 'organizations', 'action': 'manage', 'codename': 'organizations.manage', 'name': 'Manage Organizations'},
    {'module': 'teams', 'action': 'view', 'codename': 'teams.view', 'name': 'View Teams'},
    {'module': 'teams', 'action': 'create', 'codename': 'teams.create', 'name': 'Create Teams'},
    {'module': 'teams', 'action': 'edit', 'codename': 'teams.edit', 'name': 'Edit Teams'},
    {'module': 'teams', 'action': 'delete', 'codename': 'teams.delete', 'name': 'Delete Teams'},
    {'module': 'teams', 'action': 'manage', 'codename': 'teams.manage', 'name': 'Manage Teams'},
    {'module': 'forms', 'action': 'view', 'codename': 'forms.view', 'name': 'View Forms'},
    {'module': 'forms', 'action': 'create', 'codename': 'forms.create', 'name': 'Create Forms'},
    {'module': 'forms', 'action': 'edit', 'codename': 'forms.edit', 'name': 'Edit Forms'},
    {'module': 'forms', 'action': 'delete', 'codename': 'forms.delete', 'name': 'Delete Forms'},
    {'module': 'forms', 'action': 'manage', 'codename': 'forms.manage', 'name': 'Manage Forms'},
    {'module': 'workflows', 'action': 'view', 'codename': 'workflows.view', 'name': 'View Workflows'},
    {'module': 'workflows', 'action': 'create', 'codename': 'workflows.create', 'name': 'Create Workflows'},
    {'module': 'workflows', 'action': 'edit', 'codename': 'workflows.edit', 'name': 'Edit Workflows'},
    {'module': 'workflows', 'action': 'delete', 'codename': 'workflows.delete', 'name': 'Delete Workflows'},
    {'module': 'workflows', 'action': 'manage', 'codename': 'workflows.manage', 'name': 'Manage Workflows'},
    {'module': 'dashboards', 'action': 'view', 'codename': 'dashboards.view', 'name': 'View Dashboards'},
    {'module': 'dashboards', 'action': 'create', 'codename': 'dashboards.create', 'name': 'Create Dashboards'},
    {'module': 'dashboards', 'action': 'edit', 'codename': 'dashboards.edit', 'name': 'Edit Dashboards'},
    {'module': 'dashboards', 'action': 'delete', 'codename': 'dashboards.delete', 'name': 'Delete Dashboards'},
    {'module': 'dashboards', 'action': 'manage', 'codename': 'dashboards.manage', 'name': 'Manage Dashboards'},
    {'module': 'reports', 'action': 'view', 'codename': 'reports.view', 'name': 'View Reports'},
    {'module': 'reports', 'action': 'create', 'codename': 'reports.create', 'name': 'Create Reports'},
    {'module': 'reports', 'action': 'manage', 'codename': 'reports.manage', 'name': 'Manage Reports'},
    {'module': 'records', 'action': 'view', 'codename': 'records.view', 'name': 'View Records'},
    {'module': 'records', 'action': 'create', 'codename': 'records.create', 'name': 'Create Records'},
    {'module': 'records', 'action': 'edit', 'codename': 'records.edit', 'name': 'Edit Records'},
    {'module': 'records', 'action': 'delete', 'codename': 'records.delete', 'name': 'Delete Records'},
    {'module': 'records', 'action': 'manage', 'codename': 'records.manage', 'name': 'Manage Records'},
    {'module': 'tickets', 'action': 'view', 'codename': 'tickets.view', 'name': 'View Tickets'},
    {'module': 'tickets', 'action': 'create', 'codename': 'tickets.create', 'name': 'Create Tickets'},
    {'module': 'tickets', 'action': 'edit', 'codename': 'tickets.edit', 'name': 'Edit Tickets'},
    {'module': 'tickets', 'action': 'delete', 'codename': 'tickets.delete', 'name': 'Delete Tickets'},
    {'module': 'tickets', 'action': 'manage', 'codename': 'tickets.manage', 'name': 'Manage Tickets'},
    {'module': 'settings', 'action': 'view', 'codename': 'settings.view', 'name': 'View Settings'},
    {'module': 'settings', 'action': 'manage', 'codename': 'settings.manage', 'name': 'Manage Settings'},
]

SYSTEM_ROLES = [
    {'name': 'Super Admin', 'description': 'Full access to everything'},
    {'name': 'Admin', 'description': 'Administrative access within the organization'},
    {'name': 'Member', 'description': 'Standard member access'},
    {'name': 'Viewer', 'description': 'Read-only access'},
]


class Command(BaseCommand):
    help = 'Seed default permissions and system roles'

    def handle(self, *args, **options):
        self.stdout.write('Seeding permissions...')
        for perm_data in PERMISSIONS:
            perm, created = Permission.objects.get_or_create(
                codename=perm_data['codename'], defaults=perm_data
            )
            if created:
                self.stdout.write(f'  + {perm.codename}')

        self.stdout.write('Seeding system roles...')
        for role_data in SYSTEM_ROLES:
            role, created = Role.objects.get_or_create(
                name=role_data['name'], is_system=True, organization=None,
                defaults={**role_data, 'is_system': True},
            )
            if created:
                self.stdout.write(f'  + {role.name}')

        self.stdout.write('Assigning all permissions to Super Admin...')
        super_admin = Role.objects.get(name='Super Admin', is_system=True)
        for perm in Permission.objects.all():
            RolePermission.objects.get_or_create(role=super_admin, permission=perm)

        self.stdout.write(self.style.SUCCESS('Done.'))
