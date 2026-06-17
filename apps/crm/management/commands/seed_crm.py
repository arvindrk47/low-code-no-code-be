from django.core.management.base import BaseCommand
from apps.users.models import User, Organization, OrganizationMember, Permission, Role, RolePermission, UserRole
from apps.crm.models import Pipeline, PipelineStage


CRM_PERMISSIONS = [
    ('crm.view_all_leads',    'crm', 'view',   'View All Leads'),
    ('crm.view_own_leads',    'crm', 'view',   'View Own Leads'),
    ('crm.create_lead',       'crm', 'create', 'Create Lead'),
    ('crm.edit_any_lead',     'crm', 'edit',   'Edit Any Lead'),
    ('crm.edit_own_lead',     'crm', 'edit',   'Edit Own Lead'),
    ('crm.delete_lead',       'crm', 'delete', 'Delete Lead'),
    ('crm.view_all_deals',    'crm', 'view',   'View All Deals'),
    ('crm.view_own_deals',    'crm', 'view',   'View Own Deals'),
    ('crm.create_deal',       'crm', 'create', 'Create Deal'),
    ('crm.edit_any_deal',     'crm', 'edit',   'Edit Any Deal'),
    ('crm.edit_own_deal',     'crm', 'edit',   'Edit Own Deal'),
    ('crm.manage_pipeline',   'crm', 'manage', 'Manage Pipeline'),
    ('crm.view_contacts',     'crm', 'view',   'View Contacts'),
    ('crm.view_reports',      'crm', 'view',   'View CRM Reports'),
    ('crm.view_forecast',     'crm', 'view',   'View Forecast'),
]

KB_PERMISSIONS = [
    ('kb.view_articles',      'kb', 'view',   'View KB Articles'),
    ('kb.create_article',     'kb', 'create', 'Create KB Article'),
    ('kb.edit_article',       'kb', 'edit',   'Edit KB Article'),
    ('kb.publish_article',    'kb', 'manage', 'Publish KB Article'),
    ('kb.delete_article',     'kb', 'delete', 'Delete KB Article'),
    ('kb.manage_categories',  'kb', 'manage', 'Manage KB Categories'),
]

MANAGER_PERMS = [p[0] for p in CRM_PERMISSIONS + KB_PERMISSIONS]

EMPLOYEE_PERMS = [
    'crm.view_own_leads', 'crm.create_lead', 'crm.edit_own_lead',
    'crm.view_own_deals', 'crm.create_deal', 'crm.edit_own_deal',
    'crm.view_contacts',
    'kb.view_articles', 'kb.create_article', 'kb.edit_article',
]

DEFAULT_PIPELINE_STAGES = [
    {'name': 'Lead In',      'order': 0, 'probability': 10, 'color': '#94A3B8', 'is_won': False, 'is_lost': False},
    {'name': 'Qualified',    'order': 1, 'probability': 30, 'color': '#3B82F6', 'is_won': False, 'is_lost': False},
    {'name': 'Proposal',     'order': 2, 'probability': 50, 'color': '#8B5CF6', 'is_won': False, 'is_lost': False},
    {'name': 'Negotiation',  'order': 3, 'probability': 75, 'color': '#F59E0B', 'is_won': False, 'is_lost': False},
    {'name': 'Closed Won',   'order': 4, 'probability': 100,'color': '#10B981', 'is_won': True,  'is_lost': False},
    {'name': 'Closed Lost',  'order': 5, 'probability': 0,  'color': '#EF4444', 'is_won': False, 'is_lost': True },
]


class Command(BaseCommand):
    help = 'Seed CRM and KB permissions, roles, and assign Manager role to demouser@gmail.com'

    def handle(self, *args, **options):
        self.stdout.write('Seeding CRM + KB permissions...')

        # 1 — Create permissions
        all_perms = {}
        for codename, module, action, name in CRM_PERMISSIONS + KB_PERMISSIONS:
            perm, created = Permission.objects.get_or_create(
                codename=codename,
                defaults={'module': module, 'action': action, 'name': name},
            )
            all_perms[codename] = perm
            if created:
                self.stdout.write(f'  + Permission: {codename}')

        # 2 — Create Manager role (system-level)
        manager_role, _ = Role.objects.get_or_create(
            name='CRM Manager',
            defaults={'description': 'Full CRM access — view all records, reports, pipeline', 'is_system': True},
        )
        for codename in MANAGER_PERMS:
            RolePermission.objects.get_or_create(role=manager_role, permission=all_perms[codename])
        self.stdout.write(f'  ✓ Role: CRM Manager ({len(MANAGER_PERMS)} permissions)')

        # 3 — Create Employee role (system-level)
        employee_role, _ = Role.objects.get_or_create(
            name='CRM Employee',
            defaults={'description': 'Restricted CRM access — own leads and deals only', 'is_system': True},
        )
        for codename in EMPLOYEE_PERMS:
            RolePermission.objects.get_or_create(role=employee_role, permission=all_perms[codename])
        self.stdout.write(f'  ✓ Role: CRM Employee ({len(EMPLOYEE_PERMS)} permissions)')

        # 4 — Assign Manager role to demouser@gmail.com
        try:
            demo_user = User.objects.get(email='demouser@gmail.com')
        except User.DoesNotExist:
            self.stdout.write(self.style.WARNING('  ⚠ demouser@gmail.com not found — skipping role assignment'))
            demo_user = None

        if demo_user:
            member = OrganizationMember.objects.filter(user=demo_user, is_active=True).first()
            if member:
                org = member.organization
                ur, created = UserRole.objects.get_or_create(
                    user=demo_user, role=manager_role, organization=org,
                    defaults={'is_active': True},
                )
                if not created:
                    ur.is_active = True
                    ur.save()
                self.stdout.write(f'  ✓ Assigned CRM Manager to demouser@gmail.com in org: {org.name}')
            else:
                self.stdout.write(self.style.WARNING('  ⚠ demouser@gmail.com has no active org membership'))

        # 5 — Create default pipeline for each org that doesn't have one
        for org in Organization.objects.filter(is_active=True):
            if not Pipeline.objects.filter(organization=org).exists():
                pipeline = Pipeline.objects.create(organization=org, name='Sales Pipeline', is_default=True)
                for stage_data in DEFAULT_PIPELINE_STAGES:
                    PipelineStage.objects.create(pipeline=pipeline, **stage_data)
                self.stdout.write(f'  ✓ Default pipeline created for org: {org.name}')

        self.stdout.write(self.style.SUCCESS('\nDone. CRM + KB seed complete.'))
