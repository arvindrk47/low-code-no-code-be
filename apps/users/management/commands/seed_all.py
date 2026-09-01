"""
Comprehensive demo data seeder.
Idempotent: safe to run multiple times.
"""
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.utils import timezone
from datetime import timedelta

from apps.users.models import User, Organization
from apps.itsm.models import (
    Category as ItsmCategory, SLAPolicy, Ticket, Problem, Change, Release,
    ServiceCatalogItem, Asset,
)
from apps.kb.models import Category as KbCategory, Article
from apps.forms.models import FormDefinition, FormSubmission


class Command(BaseCommand):
    help = 'Seed all apps with comprehensive demo data'

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING('=== seed_all starting ==='))

        org = Organization.objects.filter(slug='western').first()
        if not org:
            self.stdout.write(self.style.ERROR('Western org not found. Run seed_demo first.'))
            return

        user = User.objects.filter(email='demouser@gmail.com').first()
        if not user:
            self.stdout.write(self.style.ERROR('demouser@gmail.com not found. Run seed_demo first.'))
            return

        self.stdout.write(f'  Using org: {org.name}, user: {user.email}')

        now = timezone.now()
        two_weeks = now + timedelta(weeks=2)

        # ── ITSM Categories ───────────────────────────────────────────────────
        self.stdout.write('\n  [ITSM] Categories...')
        cat_data = [
            ('Hardware', '🖥️', '#3B82F6'),
            ('Software', '💾', '#8B5CF6'),
            ('Network', '🌐', '#10B981'),
            ('Security', '🔒', '#EF4444'),
            ('HR Services', '👥', '#F59E0B'),
            ('Facilities', '🏢', '#6B7280'),
        ]
        itsm_cats = {}
        for order, (name, icon, color) in enumerate(cat_data):
            cat, _ = ItsmCategory.objects.get_or_create(
                organization=org, name=name,
                defaults={'icon': icon, 'color': color, 'order': order, 'is_active': True},
            )
            itsm_cats[name] = cat
        self.stdout.write(f'    {len(itsm_cats)} categories ready')

        # ── SLA Policies ──────────────────────────────────────────────────────
        self.stdout.write('  [ITSM] SLA Policies...')
        sla_data = [
            ('Critical SLA', 'critical', 1, 4, False),
            ('High SLA', 'high', 4, 8, False),
            ('Standard SLA', 'medium', 8, 24, True),
            ('Low SLA', 'low', 24, 72, False),
        ]
        sla_map = {}
        for (name, priority, resp, resol, is_default) in sla_data:
            sla, _ = SLAPolicy.objects.get_or_create(
                organization=org, priority=priority,
                defaults={
                    'name': name,
                    'response_time_hours': resp,
                    'resolution_time_hours': resol,
                    'is_default': is_default,
                    'is_active': True,
                },
            )
            sla_map[priority] = sla
        self.stdout.write(f'    {len(sla_map)} SLA policies ready')

        # ── Tickets ───────────────────────────────────────────────────────────
        self.stdout.write('  [ITSM] Tickets...')
        tickets_data = [
            ("Laptop won't boot after Windows update", 'incident', 'critical', 'in_progress', 'Hardware'),
            ("Cannot access SharePoint", 'incident', 'high', 'open', 'Software'),
            ("VPN keeps disconnecting", 'incident', 'medium', 'open', 'Network'),
            ("Request for Adobe Creative Cloud license", 'service_request', 'medium', 'pending', 'Software'),
            ("Office chair broken", 'incident', 'low', 'resolved', 'Facilities'),
            ("Printer offline on 3rd floor", 'incident', 'medium', 'open', 'Hardware'),
            ("Password reset for new employee", 'service_request', 'low', 'resolved', 'HR Services'),
            ("Email not syncing on mobile", 'incident', 'medium', 'in_progress', 'Software'),
            ("Request new laptop for Sarah Chen", 'service_request', 'high', 'pending', 'Hardware'),
            ("Antivirus not updating", 'incident', 'low', 'open', 'Security'),
            ("Monitor flicker on second display", 'incident', 'low', 'open', 'Hardware'),
            ("Teams audio not working in meeting rooms", 'incident', 'high', 'in_progress', 'Software'),
            ("Access request for Finance ERP", 'service_request', 'medium', 'open', 'Security'),
            ("Keyboard repeat key stuck", 'incident', 'low', 'resolved', 'Hardware'),
            ("Wi-Fi drops in Building B", 'incident', 'critical', 'open', 'Network'),
        ]
        ticket_count = 0
        for (title, typ, priority, stat, cat_name) in tickets_data:
            if not Ticket.objects.filter(organization=org, title=title).exists():
                Ticket.objects.create(
                    organization=org,
                    title=title,
                    type=typ,
                    priority=priority,
                    status=stat,
                    category=itsm_cats.get(cat_name),
                    submitter=user,
                    created_by=user,
                    sla_policy=sla_map.get(priority),
                )
                ticket_count += 1
        self.stdout.write(f'    {ticket_count} tickets created')

        # ── Problems ──────────────────────────────────────────────────────────
        self.stdout.write('  [ITSM] Problems...')
        problems_data = [
            ("Recurring VPN failures during peak hours", 'open', 'high',
             'Unknown root cause', 'Restart VPN client and reconnect'),
            ("SharePoint performance degradation", 'investigating', 'medium',
             'Under investigation', 'Access via browser instead of desktop client'),
            ("Email relay delays", 'open', 'medium', '', 'None currently'),
            ("Printer driver incompatibility across fleet", 'resolved', 'low',
             'Driver version mismatch after OS update', 'Rollback to driver v3.1.2'),
        ]
        prob_count = 0
        for (title, stat, priority, root_cause, workaround) in problems_data:
            if not Problem.objects.filter(organization=org, title=title).exists():
                Problem.objects.create(
                    organization=org,
                    title=title,
                    status=stat,
                    priority=priority,
                    root_cause=root_cause,
                    workaround=workaround,
                    assignee=user,
                    created_by=user,
                )
                prob_count += 1
        self.stdout.write(f'    {prob_count} problems created')

        # ── Changes ───────────────────────────────────────────────────────────
        self.stdout.write('  [ITSM] Changes...')
        changes_data = [
            ("Upgrade Exchange Server to 2022", 'normal', 'approved', 'medium', 'medium'),
            ("Deploy MFA for all user accounts", 'standard', 'review', 'low', 'high'),
            ("Network switch firmware update – Building A", 'standard', 'approved', 'low', 'medium'),
            ("Migrate file server to SharePoint", 'normal', 'draft', 'high', 'high'),
            ("Emergency patch: critical SSL vulnerability", 'emergency', 'implementing', 'critical', 'critical'),
            ("Office 365 license reallocation", 'standard', 'approved', 'low', 'low'),
        ]
        change_count = 0
        for (title, ctype, stat, risk, impact) in changes_data:
            if not Change.objects.filter(organization=org, title=title).exists():
                Change.objects.create(
                    organization=org,
                    title=title,
                    type=ctype,
                    status=stat,
                    risk=risk,
                    impact=impact,
                    planned_start=two_weeks if stat == 'approved' else None,
                    planned_end=two_weeks + timedelta(days=1) if stat == 'approved' else None,
                    assignee=user,
                    created_by=user,
                )
                change_count += 1
        self.stdout.write(f'    {change_count} changes created')

        # ── Releases ──────────────────────────────────────────────────────────
        self.stdout.write('  [ITSM] Releases...')
        releases_data = [
            ("Q3 2026 Infrastructure Update", "3.2.0", "in_progress", two_weeks),
            ("Security Patch Bundle August 2026", "SEC-2026-08", "planned", two_weeks + timedelta(weeks=2)),
            ("Office Migration Phase 2", "2.0", "draft", None),
        ]
        rel_count = 0
        for (title, version, stat, planned_date) in releases_data:
            if not Release.objects.filter(organization=org, title=title).exists():
                Release.objects.create(
                    organization=org,
                    title=title,
                    version=version,
                    status=stat,
                    planned_date=planned_date,
                    assignee=user,
                    created_by=user,
                )
                rel_count += 1
        self.stdout.write(f'    {rel_count} releases created')

        # ── Service Catalog Categories ─────────────────────────────────────────
        self.stdout.write('  [ITSM] Catalog categories...')
        catalog_cat_data = [
            ('IT Services', '💻', '#3B82F6'),
            ('HR Services', '👥', '#8B5CF6'),
            ('Finance', '💰', '#F59E0B'),
            ('Facilities', '🏢', '#6B7280'),
        ]
        catalog_cats = {}
        for order, (name, icon, color) in enumerate(catalog_cat_data):
            cat, _ = ItsmCategory.objects.get_or_create(
                organization=org, name=name,
                defaults={'icon': icon, 'color': color, 'order': 10 + order, 'is_active': True},
            )
            catalog_cats[name] = cat
        self.stdout.write(f'    {len(catalog_cats)} catalog categories ready')

        # ── Service Catalog Items ─────────────────────────────────────────────
        self.stdout.write('  [ITSM] Catalog items...')
        catalog_items = [
            {
                'name': 'New Laptop Request',
                'category': 'IT Services',
                'description': 'Request a new laptop for an employee.',
                'price': 0,
                'approval_required': True,
                'fulfillment_time_hours': 120,
                'form_schema': [
                    {'key': 'department', 'label': 'Department', 'type': 'text', 'required': True},
                    {'key': 'specs', 'label': 'Required Specs', 'type': 'select', 'options': ['Standard', 'Developer', 'Designer'], 'required': True},
                    {'key': 'justification', 'label': 'Business Justification', 'type': 'textarea', 'required': True},
                ],
            },
            {
                'name': 'Software License Request',
                'category': 'IT Services',
                'description': 'Request a new software license.',
                'price': 0,
                'approval_required': True,
                'fulfillment_time_hours': 72,
                'form_schema': [
                    {'key': 'software_name', 'label': 'Software Name', 'type': 'text', 'required': True},
                    {'key': 'vendor', 'label': 'Vendor', 'type': 'text', 'required': True},
                    {'key': 'cost', 'label': 'Estimated Cost', 'type': 'text', 'required': False},
                    {'key': 'justification', 'label': 'Justification', 'type': 'textarea', 'required': True},
                ],
            },
            {
                'name': 'VPN Access Request',
                'category': 'IT Services',
                'description': 'Request VPN access for remote work.',
                'price': 0,
                'approval_required': False,
                'fulfillment_time_hours': 24,
                'form_schema': [
                    {'key': 'employee_id', 'label': 'Employee ID', 'type': 'text', 'required': True},
                    {'key': 'remote_location', 'label': 'Remote Location', 'type': 'text', 'required': True},
                ],
            },
            {
                'name': 'Leave Request',
                'category': 'HR Services',
                'description': 'Submit a leave request for approval.',
                'price': 0,
                'approval_required': True,
                'fulfillment_time_hours': 24,
                'form_schema': [
                    {'key': 'leave_type', 'label': 'Leave Type', 'type': 'select', 'options': ['Annual Leave', 'Sick Leave', 'Unpaid Leave', 'Maternity/Paternity'], 'required': True},
                    {'key': 'start_date', 'label': 'Start Date', 'type': 'text', 'required': True},
                    {'key': 'end_date', 'label': 'End Date', 'type': 'text', 'required': True},
                    {'key': 'notes', 'label': 'Notes', 'type': 'textarea', 'required': False},
                ],
            },
            {
                'name': 'New Employee Onboarding',
                'category': 'HR Services',
                'description': 'Initiate onboarding for a new employee.',
                'price': 0,
                'approval_required': True,
                'fulfillment_time_hours': 72,
                'form_schema': [
                    {'key': 'employee_name', 'label': 'Employee Name', 'type': 'text', 'required': True},
                    {'key': 'start_date', 'label': 'Start Date', 'type': 'text', 'required': True},
                    {'key': 'department', 'label': 'Department', 'type': 'text', 'required': True},
                    {'key': 'role', 'label': 'Role / Job Title', 'type': 'text', 'required': True},
                ],
            },
            {
                'name': 'Expense Reimbursement',
                'category': 'Finance',
                'description': 'Submit a request for expense reimbursement.',
                'price': 0,
                'approval_required': True,
                'fulfillment_time_hours': 120,
                'form_schema': [
                    {'key': 'amount', 'label': 'Amount ($)', 'type': 'text', 'required': True},
                    {'key': 'expense_date', 'label': 'Expense Date', 'type': 'text', 'required': True},
                    {'key': 'category', 'label': 'Category', 'type': 'select', 'options': ['Travel', 'Meals', 'Equipment', 'Other'], 'required': True},
                    {'key': 'receipt_attached', 'label': 'Receipt Attached?', 'type': 'select', 'options': ['Yes', 'No'], 'required': True},
                ],
            },
            {
                'name': 'Office Supplies Request',
                'category': 'Facilities',
                'description': 'Request office supplies for your team.',
                'price': 0,
                'approval_required': False,
                'fulfillment_time_hours': 48,
                'form_schema': [
                    {'key': 'items', 'label': 'Items Required', 'type': 'textarea', 'required': True},
                    {'key': 'quantity', 'label': 'Quantity', 'type': 'text', 'required': True},
                    {'key': 'required_by', 'label': 'Required By', 'type': 'text', 'required': False},
                ],
            },
            {
                'name': 'Visitor Access Pass',
                'category': 'Facilities',
                'description': 'Request a temporary visitor access pass.',
                'price': 0,
                'approval_required': False,
                'fulfillment_time_hours': 24,
                'form_schema': [
                    {'key': 'visitor_name', 'label': 'Visitor Name', 'type': 'text', 'required': True},
                    {'key': 'company', 'label': 'Company', 'type': 'text', 'required': True},
                    {'key': 'visit_date', 'label': 'Visit Date', 'type': 'text', 'required': True},
                    {'key': 'host_name', 'label': 'Host Name', 'type': 'text', 'required': True},
                ],
            },
        ]
        catalog_count = 0
        for order, item_data in enumerate(catalog_items):
            cat_name = item_data.pop('category')
            cat = catalog_cats.get(cat_name) or itsm_cats.get(cat_name)
            if not ServiceCatalogItem.objects.filter(organization=org, name=item_data['name']).exists():
                ServiceCatalogItem.objects.create(
                    organization=org,
                    category=cat,
                    order=order,
                    is_active=True,
                    sla_policy=sla_map.get('medium'),
                    **item_data,
                )
                catalog_count += 1
            item_data['category'] = cat_name
        self.stdout.write(f'    {catalog_count} catalog items created')

        # ── Assets ────────────────────────────────────────────────────────────
        self.stdout.write('  [ITSM] Assets...')
        assets_data = [
            ('MacBook Pro 14" M3 — Unit 1', 'hardware', 'in_use', 'Apple', 'MacBook Pro 14"', 'SN-MBP-001'),
            ('MacBook Pro 14" M3 — Unit 2', 'hardware', 'in_use', 'Apple', 'MacBook Pro 14"', 'SN-MBP-002'),
            ('MacBook Pro 14" M3 — Unit 3', 'hardware', 'in_use', 'Apple', 'MacBook Pro 14"', 'SN-MBP-003'),
            ('Dell XPS 15', 'hardware', 'in_use', 'Dell', 'XPS 15', 'SN-DELL-001'),
            ('iPhone 14 Pro', 'hardware', 'in_use', 'Apple', 'iPhone 14 Pro', 'SN-IPH-001'),
            ('iPad Pro M2', 'hardware', 'available', 'Apple', 'iPad Pro M2', 'SN-IPAD-001'),
            ('Dell 27" Monitor — Unit 1', 'hardware', 'in_use', 'Dell', 'U2722D', 'SN-MON-001'),
            ('Dell 27" Monitor — Unit 2', 'hardware', 'in_use', 'Dell', 'U2722D', 'SN-MON-002'),
            ('Cisco Catalyst 2960 Switch', 'network', 'in_use', 'Cisco', 'Catalyst 2960', 'SN-CISCO-001'),
            ('HP LaserJet Pro', 'hardware', 'in_repair', 'HP', 'LaserJet Pro M404dn', 'SN-HP-001'),
            ('Microsoft 365 Enterprise', 'software', 'in_use', 'Microsoft', 'Microsoft 365', 'LIC-M365-001'),
            ('Adobe Creative Cloud', 'software', 'in_use', 'Adobe', 'Creative Cloud', 'LIC-ACC-001'),
        ]
        asset_count = 0
        for i, (name, atype, stat, manufacturer, model, serial) in enumerate(assets_data):
            if not Asset.objects.filter(organization=org, serial_number=serial).exists():
                Asset.objects.create(
                    organization=org,
                    name=name,
                    asset_tag=f'AST-{1000 + i:04d}',
                    type=atype,
                    status=stat,
                    manufacturer=manufacturer,
                    model=model,
                    serial_number=serial,
                    assigned_to=user if stat == 'in_use' else None,
                )
                asset_count += 1
        self.stdout.write(f'    {asset_count} assets created')

        # ── KB Categories ─────────────────────────────────────────────────────
        self.stdout.write('\n  [KB] Categories...')
        kb_cat_data = [
            ('Getting Started', '🚀', '#3B82F6', 0),
            ('IT Support', '💻', '#10B981', 1),
            ('HR & Policies', '👥', '#8B5CF6', 2),
            ('Finance', '💰', '#F59E0B', 3),
            ('Security', '🔒', '#EF4444', 4),
        ]
        kb_cats = {}
        for (name, icon, color, order) in kb_cat_data:
            cat_slug = slugify(name)
            cat, _ = KbCategory.objects.get_or_create(
                organization=org, slug=cat_slug,
                defaults={'name': name, 'icon': icon, 'color': color, 'order': order, 'is_active': True},
            )
            kb_cats[name] = cat
        self.stdout.write(f'    {len(kb_cats)} KB categories ready')

        # ── KB Articles ───────────────────────────────────────────────────────
        self.stdout.write('  [KB] Articles...')
        articles_data = [
            {
                'title': 'How to Reset Your Password',
                'category': 'IT Support',
                'excerpt': 'Step-by-step guide for self-service password reset.',
                'tags': ['password', 'account', 'access'],
                'helpful_yes': 142,
                'helpful_no': 8,
                'views': 1204,
                'blocks': [
                    {'type': 'paragraph', 'content': 'Forgetting your password happens to everyone. Follow the steps below to reset it yourself without contacting IT support.'},
                    {'type': 'heading', 'level': 2, 'content': 'Steps to Reset Your Password'},
                    {'type': 'list', 'items': [
                        'Go to the login page at https://app.yourcompany.com',
                        'Click "Forgot Password" below the login button',
                        'Enter your work email address',
                        'Check your inbox for a reset link (check spam if not visible)',
                        'Click the link and enter a new password',
                        'Your new password must be at least 12 characters and include a number and special character',
                    ]},
                    {'type': 'heading', 'level': 2, 'content': 'Common Issues'},
                    {'type': 'list', 'items': [
                        "Didn't receive the email? Check your spam folder or wait 2 minutes",
                        'Link expired? Request a new one from the login page',
                        'Still locked out? Contact the helpdesk via ticket',
                    ]},
                ],
            },
            {
                'title': 'Setting Up VPN on Windows and Mac',
                'category': 'IT Support',
                'excerpt': 'How to install and configure the company VPN client.',
                'tags': ['vpn', 'remote', 'network'],
                'helpful_yes': 98,
                'helpful_no': 12,
                'views': 876,
                'blocks': [
                    {'type': 'paragraph', 'content': 'The company VPN is required for accessing internal systems remotely. Follow the setup instructions for your operating system.'},
                    {'type': 'heading', 'level': 2, 'content': 'Windows Setup'},
                    {'type': 'list', 'items': [
                        'Download the VPN client from the IT portal',
                        'Run the installer as Administrator',
                        'Open the client and enter server: vpn.yourcompany.com',
                        'Use your company email and password to authenticate',
                        'Enable MFA prompt on your phone',
                    ]},
                    {'type': 'heading', 'level': 2, 'content': 'Mac Setup'},
                    {'type': 'list', 'items': [
                        'Download the Mac VPN package from the IT portal',
                        'Open the .pkg file and follow the installation wizard',
                        'Grant network extension permissions when prompted',
                        'Launch the app and connect using your company credentials',
                    ]},
                ],
            },
            {
                'title': 'Requesting a New Software License',
                'category': 'IT Support',
                'excerpt': 'How to request additional software licenses through the service catalog.',
                'tags': ['software', 'license', 'request'],
                'helpful_yes': 67,
                'helpful_no': 4,
                'views': 423,
                'blocks': [
                    {'type': 'paragraph', 'content': 'All software license requests must go through the service catalog to ensure proper procurement and compliance.'},
                    {'type': 'heading', 'level': 2, 'content': 'How to Submit a Request'},
                    {'type': 'list', 'items': [
                        'Navigate to Operations → Service Catalog',
                        'Search for "Software License Request"',
                        'Fill in the software name, vendor, and business justification',
                        'Submit the request — your manager will receive an approval notification',
                        'Typical turnaround is 3 business days after approval',
                    ]},
                    {'type': 'heading', 'level': 2, 'content': 'What Information to Provide'},
                    {'type': 'list', 'items': [
                        'Exact software name and version',
                        'Vendor name and website',
                        'Number of licenses needed',
                        'Business justification',
                    ]},
                ],
            },
            {
                'title': 'Submitting a Leave Request',
                'category': 'HR & Policies',
                'excerpt': 'Guide to submitting leave requests and understanding leave types.',
                'tags': ['leave', 'hr', 'policy'],
                'helpful_yes': 215,
                'helpful_no': 6,
                'views': 1890,
                'blocks': [
                    {'type': 'paragraph', 'content': 'All leave requests must be submitted at least 48 hours in advance (except sick leave). Emergency leave should be reported to your manager directly.'},
                    {'type': 'heading', 'level': 2, 'content': 'Leave Types Available'},
                    {'type': 'list', 'items': [
                        'Annual Leave — 20 days per year, accrued monthly',
                        'Sick Leave — 10 days per year, requires medical certificate after 3 consecutive days',
                        'Unpaid Leave — approved on a case-by-case basis',
                        'Maternity/Paternity Leave — 16 weeks maternity, 4 weeks paternity',
                    ]},
                    {'type': 'heading', 'level': 2, 'content': 'How to Submit'},
                    {'type': 'list', 'items': [
                        'Go to Operations → Service Catalog → Leave Request',
                        'Select the leave type and dates',
                        'Add notes if applicable',
                        'Submit — your manager will be notified by email',
                    ]},
                ],
            },
            {
                'title': 'Expense Reimbursement Policy',
                'category': 'HR & Policies',
                'excerpt': 'What expenses are eligible for reimbursement and how to claim them.',
                'tags': ['expense', 'finance', 'policy'],
                'helpful_yes': 88,
                'helpful_no': 14,
                'views': 634,
                'blocks': [
                    {'type': 'paragraph', 'content': 'The company reimburses reasonable business expenses incurred in the course of your duties. All claims must be submitted within 30 days of the expense.'},
                    {'type': 'heading', 'level': 2, 'content': 'Eligible Expenses'},
                    {'type': 'list', 'items': [
                        'Travel: flights, hotels, trains (economy class)',
                        'Meals: up to $50 per person for business meals',
                        'Equipment: approved equipment purchases under $200',
                        'Professional development: conference fees, training',
                    ]},
                    {'type': 'heading', 'level': 2, 'content': 'How to Claim'},
                    {'type': 'list', 'items': [
                        'Collect receipts for all expenses',
                        'Go to Service Catalog → Expense Reimbursement',
                        'Enter the amount, date, category and attach receipt',
                        'Submit — Finance will process within 5 business days',
                    ]},
                ],
            },
            {
                'title': 'Getting Started with the Platform',
                'category': 'Getting Started',
                'excerpt': 'An introduction to the low-code platform and its key features.',
                'tags': ['onboarding', 'platform', 'guide'],
                'helpful_yes': 320,
                'helpful_no': 15,
                'views': 2450,
                'blocks': [
                    {'type': 'paragraph', 'content': 'Welcome to the platform! This guide will walk you through the core features available to you as a user.'},
                    {'type': 'heading', 'level': 2, 'content': 'What You Can Do'},
                    {'type': 'list', 'items': [
                        'Submit support tickets and track their status in real time',
                        'Browse the Service Catalog and raise service requests',
                        'Search the Knowledge Base for self-service answers',
                        'View your approvals and pending requests in one place',
                    ]},
                    {'type': 'heading', 'level': 2, 'content': 'Navigation'},
                    {'type': 'list', 'items': [
                        'Use the left sidebar to switch between modules',
                        'The Operations mode shows tickets, requests and approvals',
                        'The Builder mode is for admins creating forms and workflows',
                        'The AI assistant (Ada) can guide you through any process',
                    ]},
                ],
            },
            {
                'title': 'Two-Factor Authentication Setup',
                'category': 'Security',
                'excerpt': 'How to enable and configure MFA on your account.',
                'tags': ['mfa', '2fa', 'security'],
                'helpful_yes': 176,
                'helpful_no': 22,
                'views': 1543,
                'blocks': [
                    {'type': 'paragraph', 'content': 'Two-factor authentication (2FA) adds an extra layer of security to your account. MFA is mandatory for all employees as of Q3 2026.'},
                    {'type': 'heading', 'level': 2, 'content': 'Setting Up an Authenticator App'},
                    {'type': 'list', 'items': [
                        'Download Google Authenticator or Microsoft Authenticator on your phone',
                        'Go to Account Settings → Security → Enable MFA',
                        'Scan the QR code with your authenticator app',
                        'Enter the 6-digit code to verify the setup',
                    ]},
                    {'type': 'heading', 'level': 2, 'content': 'Backup Codes'},
                    {'type': 'list', 'items': [
                        'After setup, download your backup codes',
                        'Store them securely offline',
                        'Use a backup code only if you lose access to your phone',
                        'Each backup code can only be used once',
                    ]},
                ],
            },
            {
                'title': 'How to Submit an IT Support Ticket',
                'category': 'Getting Started',
                'excerpt': 'Guide to raising IT support tickets effectively.',
                'tags': ['ticket', 'support', 'it'],
                'helpful_yes': 267,
                'helpful_no': 9,
                'views': 3100,
                'blocks': [
                    {'type': 'paragraph', 'content': 'When you have an IT issue that cannot be resolved by the knowledge base, raise a support ticket and our helpdesk team will assist you.'},
                    {'type': 'heading', 'level': 2, 'content': 'Priority Guide'},
                    {'type': 'list', 'items': [
                        'Critical: System down, no workaround, business-wide impact',
                        'High: Major degradation, many users affected',
                        'Medium: Single user impacted, workaround exists',
                        'Low: Minor inconvenience, cosmetic issue',
                    ]},
                    {'type': 'heading', 'level': 2, 'content': 'What to Include'},
                    {'type': 'list', 'items': [
                        'A clear, specific title describing the issue',
                        'Steps to reproduce the problem',
                        'Any error messages you see',
                        'When it started happening',
                        'Whether others on your team are affected',
                    ]},
                    {'type': 'heading', 'level': 2, 'content': 'How to Submit'},
                    {'type': 'list', 'items': [
                        'Go to Operations → Submit Ticket',
                        'Select the type (Incident or Service Request)',
                        'Fill in the details and priority',
                        'Click Submit — you will receive a ticket number by email',
                    ]},
                ],
            },
        ]

        article_count = 0
        for art_data in articles_data:
            art_slug = slugify(art_data['title'])
            cat = kb_cats.get(art_data['category'])
            if not Article.objects.filter(organization=org, slug=art_slug).exists():
                Article.objects.create(
                    organization=org,
                    category=cat,
                    author=user,
                    title=art_data['title'],
                    slug=art_slug,
                    excerpt=art_data['excerpt'],
                    blocks=art_data['blocks'],
                    status='published',
                    visibility='internal',
                    tags=art_data['tags'],
                    views=art_data['views'],
                    helpful_yes=art_data['helpful_yes'],
                    helpful_no=art_data['helpful_no'],
                    published_at=now - timedelta(days=30),
                    created_by=user,
                )
                article_count += 1
        self.stdout.write(f'    {article_count} KB articles created')

        # ── Form Definitions ──────────────────────────────────────────────────
        self.stdout.write('\n  [Forms] Definitions...')
        form_defs_data = [
            {
                'name': 'Leave Request Form',
                'slug': 'leave-request',
                'description': 'Submit a leave request for manager approval.',
                'fields': [
                    {'key': 'leave_type', 'label': 'Leave Type', 'type': 'select', 'options': ['Annual Leave', 'Sick Leave', 'Unpaid Leave', 'Maternity/Paternity'], 'required': True},
                    {'key': 'start_date', 'label': 'Start Date', 'type': 'text', 'required': True},
                    {'key': 'end_date', 'label': 'End Date', 'type': 'text', 'required': True},
                    {'key': 'notes', 'label': 'Additional Notes', 'type': 'textarea', 'required': False},
                ],
                'settings': {'submitMessage': 'Your leave request has been submitted. Your manager will review it shortly.'},
            },
            {
                'name': 'IT Equipment Request',
                'slug': 'it-equipment-request',
                'description': 'Request new IT equipment for your role.',
                'fields': [
                    {'key': 'equipment_type', 'label': 'Equipment Type', 'type': 'select', 'options': ['Laptop', 'Monitor', 'Keyboard', 'Mouse', 'Headset', 'Other'], 'required': True},
                    {'key': 'model_preference', 'label': 'Preferred Model (if any)', 'type': 'text', 'required': False},
                    {'key': 'department', 'label': 'Department', 'type': 'text', 'required': True},
                    {'key': 'justification', 'label': 'Business Justification', 'type': 'textarea', 'required': True},
                ],
                'settings': {'submitMessage': 'Your equipment request has been received. IT will follow up within 2 business days.'},
            },
            {
                'name': 'Feedback Survey',
                'slug': 'feedback-survey',
                'description': 'Share your feedback about our services.',
                'fields': [
                    {'key': 'rating', 'label': 'Overall Rating (1–5)', 'type': 'select', 'options': ['1 - Poor', '2 - Below Average', '3 - Average', '4 - Good', '5 - Excellent'], 'required': True},
                    {'key': 'feedback', 'label': 'Your Feedback', 'type': 'textarea', 'required': True},
                    {'key': 'would_recommend', 'label': 'Would you recommend us?', 'type': 'select', 'options': ['Yes', 'No', 'Maybe'], 'required': True},
                ],
                'settings': {'submitMessage': 'Thank you for your feedback! We appreciate your time.'},
            },
        ]

        form_count = 0
        form_map = {}
        for form_data in form_defs_data:
            if not FormDefinition.objects.filter(organization=org, slug=form_data['slug']).exists():
                fd = FormDefinition.objects.create(
                    organization=org,
                    name=form_data['name'],
                    slug=form_data['slug'],
                    description=form_data['description'],
                    fields=form_data['fields'],
                    settings=form_data['settings'],
                    status='published',
                    created_by=user,
                )
                form_map[form_data['slug']] = fd
                form_count += 1
            else:
                form_map[form_data['slug']] = FormDefinition.objects.get(organization=org, slug=form_data['slug'])
        self.stdout.write(f'    {form_count} form definitions created')

        # ── Form Submissions ──────────────────────────────────────────────────
        self.stdout.write('  [Forms] Submissions...')
        leave_form = form_map.get('leave-request')
        submissions_data = [
            {'leave_type': 'Annual Leave', 'start_date': '2026-09-01', 'end_date': '2026-09-05', 'notes': 'Family holiday'},
            {'leave_type': 'Sick Leave', 'start_date': '2026-08-20', 'end_date': '2026-08-21', 'notes': 'Fever'},
            {'leave_type': 'Annual Leave', 'start_date': '2026-10-13', 'end_date': '2026-10-17', 'notes': 'Long weekend trip'},
            {'leave_type': 'Unpaid Leave', 'start_date': '2026-09-15', 'end_date': '2026-09-19', 'notes': 'Personal reasons'},
            {'leave_type': 'Maternity/Paternity', 'start_date': '2026-11-01', 'end_date': '2027-01-31', 'notes': 'Parental leave'},
        ]
        statuses = ['pending', 'approved', 'rejected', 'pending', 'approved']
        sub_count = 0
        if leave_form and FormSubmission.objects.filter(form=leave_form).count() == 0:
            for i, (sub_data, stat) in enumerate(zip(submissions_data, statuses)):
                FormSubmission.objects.create(
                    form=leave_form,
                    organization=org,
                    data=sub_data,
                    status=stat,
                    submitted_by=user,
                )
                sub_count += 1
        self.stdout.write(f'    {sub_count} form submissions created')

        # ── LMS Seed ─────────────────────────────────────────────────────────
        self.stdout.write('  Seeding LMS...')
        from apps.lms.models import (
            LMSCategory, LMSCourse, LMSModule, LMSLesson,
            LMSQuiz, LMSQuestion, LMSEnrollment, LMSPath, LMSPathCourse,
        )
        user = User.objects.filter(email='admin@gmail.com').first() or user

        lms_cats = []
        for cat_data in [
            {'name': 'Technology', 'slug': 'technology', 'icon': 'Monitor', 'color': '#3B82F6'},
            {'name': 'Leadership', 'slug': 'leadership', 'icon': 'Star', 'color': '#8B5CF6'},
            {'name': 'Compliance', 'slug': 'compliance', 'icon': 'Shield', 'color': '#10B981'},
            {'name': 'Operations', 'slug': 'operations', 'icon': 'Settings', 'color': '#F59E0B'},
        ]:
            cat, _ = LMSCategory.objects.get_or_create(
                organization=org, slug=cat_data['slug'],
                defaults={**cat_data, 'created_by': user}
            )
            lms_cats.append(cat)

        tech_cat, lead_cat, comp_cat, ops_cat = lms_cats

        courses_data = [
            {'name': 'Introduction to Python', 'slug': 'intro-python', 'category': tech_cat, 'level': 'beginner', 'status': 'published', 'duration_hours': 8, 'description': 'Learn Python fundamentals from scratch.', 'tags': ['python', 'programming']},
            {'name': 'Leadership Essentials', 'slug': 'leadership-essentials', 'category': lead_cat, 'level': 'intermediate', 'status': 'published', 'duration_hours': 6, 'description': 'Core leadership skills for managers.', 'tags': ['leadership', 'management']},
            {'name': 'Data Privacy & GDPR', 'slug': 'gdpr-compliance', 'category': comp_cat, 'level': 'beginner', 'status': 'published', 'duration_hours': 3, 'description': 'GDPR compliance training for all employees.', 'tags': ['gdpr', 'compliance']},
            {'name': 'Advanced Excel for Business', 'slug': 'advanced-excel', 'category': ops_cat, 'level': 'intermediate', 'status': 'published', 'duration_hours': 5, 'description': 'Master Excel pivot tables, VLOOKUP, and dashboards.', 'tags': ['excel', 'data']},
            {'name': 'Cybersecurity Fundamentals', 'slug': 'cybersecurity-fundamentals', 'category': tech_cat, 'level': 'beginner', 'status': 'published', 'duration_hours': 4, 'description': 'Security awareness training for all staff.', 'tags': ['security', 'awareness']},
            {'name': 'Project Management Basics', 'slug': 'project-management', 'category': ops_cat, 'level': 'beginner', 'status': 'published', 'duration_hours': 10, 'description': 'Learn PM methodologies: Agile, Scrum, Waterfall.', 'tags': ['pm', 'agile', 'scorm']},
        ]

        lms_courses = []
        for cd in courses_data:
            course, _ = LMSCourse.objects.get_or_create(
                organization=org, slug=cd['slug'],
                defaults={**cd, 'created_by': user}
            )
            lms_courses.append(course)

        if lms_courses:
            c = lms_courses[0]
            m1, _ = LMSModule.objects.get_or_create(course=c, title='Getting Started', defaults={'order': 1, 'module_type': 'video'})
            LMSLesson.objects.get_or_create(module=m1, title='Welcome to Python', defaults={'order': 1, 'content_type': 'video', 'duration_minutes': 10})
            LMSLesson.objects.get_or_create(module=m1, title='Setting Up Your Environment', defaults={'order': 2, 'content_type': 'video', 'duration_minutes': 15})
            m2, _ = LMSModule.objects.get_or_create(course=c, title='Python Basics', defaults={'order': 2, 'module_type': 'video'})
            LMSLesson.objects.get_or_create(module=m2, title='Variables and Data Types', defaults={'order': 1, 'content_type': 'video', 'duration_minutes': 20})
            LMSLesson.objects.get_or_create(module=m2, title='Control Flow', defaults={'order': 2, 'content_type': 'video', 'duration_minutes': 25})

            quiz, _ = LMSQuiz.objects.get_or_create(course=c, title='Python Basics Quiz', defaults={'pass_score': 70, 'max_attempts': 3})
            LMSQuestion.objects.get_or_create(quiz=quiz, text='What is Python?', defaults={'question_type': 'mcq', 'options': ['A scripting language', 'A snake species', 'Both', 'A database'], 'correct_answer': ['A scripting language'], 'points': 1, 'order': 1})
            LMSQuestion.objects.get_or_create(quiz=quiz, text='Python is dynamically typed.', defaults={'question_type': 'true_false', 'options': ['True', 'False'], 'correct_answer': ['True'], 'points': 1, 'order': 2})

        path, _ = LMSPath.objects.get_or_create(
            organization=org, slug='new-employee-path',
            defaults={'name': 'New Employee Learning Path', 'status': 'published', 'description': 'Mandatory training for all new hires.', 'created_by': user}
        )
        for i, course in enumerate([lms_courses[2], lms_courses[4], lms_courses[0]]):
            LMSPathCourse.objects.get_or_create(path=path, course=course, defaults={'order': i + 1, 'is_required': True})

        if len(lms_courses) >= 5:
            LMSEnrollment.objects.get_or_create(organization=org, user=user, course=lms_courses[0], defaults={'status': 'active', 'progress_percent': 45})
            LMSEnrollment.objects.get_or_create(organization=org, user=user, course=lms_courses[2], defaults={'status': 'completed', 'progress_percent': 100})
            LMSEnrollment.objects.get_or_create(organization=org, user=user, course=lms_courses[4], defaults={'status': 'active', 'progress_percent': 20})

        self.stdout.write(self.style.SUCCESS('  LMS seed complete'))

        # ── HR Seed ───────────────────────────────────────────────────────────
        from apps.hr.models import HRLeaveType, HRLeaveRequest, HRExpenseClaim, HRExpenseItem, HRCase
        import datetime as dt_mod

        leave_types_data = [
            {'name': 'Annual Leave', 'code': 'AL', 'days_per_year': 21, 'is_paid': True},
            {'name': 'Sick Leave', 'code': 'SL', 'days_per_year': 10, 'is_paid': True},
            {'name': 'Maternity Leave', 'code': 'ML', 'days_per_year': 90, 'is_paid': True},
            {'name': 'Paternity Leave', 'code': 'PL', 'days_per_year': 10, 'is_paid': True},
            {'name': 'Unpaid Leave', 'code': 'UL', 'days_per_year': 30, 'is_paid': False},
        ]
        leave_type_objs = []
        for lt in leave_types_data:
            obj, _ = HRLeaveType.objects.get_or_create(organization=org, code=lt['code'], defaults=lt)
            leave_type_objs.append(obj)

        HRLeaveRequest.objects.get_or_create(
            organization=org, requested_by=user,
            start_date=dt_mod.date(2026, 9, 1), end_date=dt_mod.date(2026, 9, 5),
            defaults={'leave_type': leave_type_objs[0], 'days': 5, 'reason': 'Family vacation', 'status': 'approved', 'approver': user, 'reviewed_at': timezone.now()}
        )
        HRLeaveRequest.objects.get_or_create(
            organization=org, requested_by=user,
            start_date=dt_mod.date(2026, 8, 20), end_date=dt_mod.date(2026, 8, 20),
            defaults={'leave_type': leave_type_objs[1], 'days': 1, 'reason': 'Doctor appointment', 'status': 'pending'}
        )

        claim, created = HRExpenseClaim.objects.get_or_create(
            organization=org, submitted_by=user, title='Q3 Sales Conference',
            defaults={'description': 'Travel and accommodation for Q3 sales conference', 'status': 'submitted', 'currency': 'USD', 'total_amount': 855.00}
        )
        if created:
            HRExpenseItem.objects.create(claim=claim, description='Flight tickets', category='travel', amount=450.00, expense_date=dt_mod.date(2026, 8, 10))
            HRExpenseItem.objects.create(claim=claim, description='Hotel (2 nights)', category='accommodation', amount=320.00, expense_date=dt_mod.date(2026, 8, 11))
            HRExpenseItem.objects.create(claim=claim, description='Conference dinner', category='meals', amount=85.00, expense_date=dt_mod.date(2026, 8, 12))

        HRCase.objects.get_or_create(
            organization=org, raised_by=user, subject='Workload Distribution Concern',
            defaults={'case_type': 'performance', 'description': 'Requesting review of current workload allocation across the team.', 'status': 'in_review', 'assigned_to': user}
        )

        self.stdout.write(self.style.SUCCESS('  HR seed complete'))

        # ── Procurement Seed ──────────────────────────────────────────────────
        from apps.procurement.models import Vendor, PurchaseRequisition, PurchaseOrder, Budget, BudgetLineItem

        vendors_data = [
            {'name': 'TechSupplies Ltd', 'code': 'TSL', 'category': 'it', 'contact_email': 'sales@techsupplies.com', 'status': 'active', 'rating': 4.5, 'payment_terms': 'Net 30'},
            {'name': 'Office Pro', 'code': 'OFP', 'category': 'facilities', 'contact_email': 'orders@officepro.com', 'status': 'active', 'rating': 4.2, 'payment_terms': 'Net 15'},
            {'name': 'CloudServices Inc', 'code': 'CSI', 'category': 'it', 'contact_email': 'billing@cloudservices.com', 'status': 'active', 'rating': 4.8, 'payment_terms': 'Monthly'},
            {'name': 'Consultancy Group', 'code': 'CG', 'category': 'consulting', 'contact_email': 'info@consultancygroup.com', 'status': 'active', 'rating': 3.9, 'payment_terms': 'Net 45'},
        ]
        vendor_objs = []
        for vd in vendors_data:
            v, _ = Vendor.objects.get_or_create(organization=org, code=vd['code'], defaults={**vd, 'created_by': user})
            vendor_objs.append(v)

        pr, pr_created = PurchaseRequisition.objects.get_or_create(
            organization=org, title='Q4 Laptop Procurement',
            defaults={
                'requester': user, 'department': 'Engineering', 'priority': 'high',
                'status': 'approved', 'approver': user,
                'items': [{'name': 'MacBook Pro 14"', 'qty': 5, 'unit': 'unit', 'unit_price': 2499.00, 'total': 12495.00}],
                'estimated_total': 12495.00, 'currency': 'USD',
                'required_by_date': dt_mod.date(2026, 10, 1),
                'justification': 'Annual hardware refresh for engineering team',
            }
        )
        if pr_created and vendor_objs:
            PurchaseOrder.objects.create(
                organization=org, requisition=pr, vendor=vendor_objs[0],
                items=pr.items, total_amount=pr.estimated_total, currency='USD',
                status='sent', delivery_date=dt_mod.date(2026, 9, 25),
                payment_terms='Net 30', created_by=user,
            )

        PurchaseRequisition.objects.get_or_create(
            organization=org, title='Office Supplies - August',
            defaults={
                'requester': user, 'department': 'Operations', 'priority': 'medium',
                'status': 'submitted',
                'items': [
                    {'name': 'A4 Paper (box)', 'qty': 10, 'unit': 'box', 'unit_price': 25.00, 'total': 250.00},
                    {'name': 'Pens (box)', 'qty': 5, 'unit': 'box', 'unit_price': 12.00, 'total': 60.00},
                ],
                'estimated_total': 310.00, 'currency': 'USD',
            }
        )

        budget, _ = Budget.objects.get_or_create(
            organization=org, department='Engineering', fiscal_year=2026,
            defaults={'total_budget': 150000, 'allocated': 120000, 'spent': 85000, 'currency': 'USD', 'created_by': user}
        )
        BudgetLineItem.objects.get_or_create(budget=budget, category='Hardware', month=8, defaults={'allocated': 20000, 'spent': 12495})
        BudgetLineItem.objects.get_or_create(budget=budget, category='Software Licenses', month=8, defaults={'allocated': 15000, 'spent': 8200})
        BudgetLineItem.objects.get_or_create(budget=budget, category='Training', month=8, defaults={'allocated': 5000, 'spent': 3500})

        Budget.objects.get_or_create(
            organization=org, department='Operations', fiscal_year=2026,
            defaults={'total_budget': 80000, 'allocated': 65000, 'spent': 42000, 'currency': 'USD', 'created_by': user}
        )

        self.stdout.write(self.style.SUCCESS('  Procurement seed complete'))

        # ── Summary ───────────────────────────────────────────────────────────
        self.stdout.write('\n' + self.style.SUCCESS('=== seed_all complete ==='))
        self.stdout.write(f'  ITSM categories:   {ItsmCategory.objects.filter(organization=org).count()}')
        self.stdout.write(f'  SLA policies:      {SLAPolicy.objects.filter(organization=org).count()}')
        self.stdout.write(f'  Tickets:           {Ticket.objects.filter(organization=org).count()}')
        self.stdout.write(f'  Problems:          {Problem.objects.filter(organization=org).count()}')
        self.stdout.write(f'  Changes:           {Change.objects.filter(organization=org).count()}')
        self.stdout.write(f'  Releases:          {Release.objects.filter(organization=org).count()}')
        self.stdout.write(f'  Catalog items:     {ServiceCatalogItem.objects.filter(organization=org).count()}')
        self.stdout.write(f'  Assets:            {Asset.objects.filter(organization=org).count()}')
        self.stdout.write(f'  KB categories:     {KbCategory.objects.filter(organization=org).count()}')
        self.stdout.write(f'  KB articles:       {Article.objects.filter(organization=org).count()}')
        self.stdout.write(f'  Form definitions:  {FormDefinition.objects.filter(organization=org).count()}')
        self.stdout.write(f'  Form submissions:  {FormSubmission.objects.filter(organization=org).count()}')
