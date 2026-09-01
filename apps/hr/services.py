from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import HRLeaveType, HRLeaveRequest, HRExpenseClaim, HRExpenseItem, HRCase


class HRLeaveTypeService:
    @staticmethod
    def list(org):
        return HRLeaveType.objects.filter(organization=org, is_active=True)

    @staticmethod
    def create(data, org):
        return HRLeaveType.objects.create(**data, organization=org)

    @staticmethod
    def get(pk, org):
        return get_object_or_404(HRLeaveType, id=pk, organization=org)

    @staticmethod
    def update(obj, data):
        for k, v in data.items():
            setattr(obj, k, v)
        obj.save()
        return obj


class HRLeaveRequestService:
    @staticmethod
    def list(org, filters=None):
        qs = HRLeaveRequest.objects.filter(
            organization=org, is_deleted=False
        ).select_related('leave_type', 'requested_by', 'approver')
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('user'):
                qs = qs.filter(requested_by=filters['user'])
        return qs

    @staticmethod
    def my_requests(org, user):
        return HRLeaveRequest.objects.filter(
            organization=org, requested_by=user, is_deleted=False
        ).select_related('leave_type', 'approver')

    @staticmethod
    def get(pk, org):
        return get_object_or_404(HRLeaveRequest, id=pk, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        data.pop('organization', None)
        data.pop('requested_by', None)
        leave_type_id = data.pop('leave_type_id', None)
        if leave_type_id:
            data['leave_type'] = get_object_or_404(HRLeaveType, id=leave_type_id, organization=org)
        return HRLeaveRequest.objects.create(**data, organization=org, requested_by=user, status='pending')

    @staticmethod
    def update(leave, data):
        for k, v in data.items():
            setattr(leave, k, v)
        leave.save()
        return leave

    @staticmethod
    def approve(leave, user, comment=''):
        leave.status = 'approved'
        leave.approver = user
        leave.approver_comment = comment
        leave.reviewed_at = timezone.now()
        leave.save()
        return leave

    @staticmethod
    def reject(leave, user, comment=''):
        leave.status = 'rejected'
        leave.approver = user
        leave.approver_comment = comment
        leave.reviewed_at = timezone.now()
        leave.save()
        return leave

    @staticmethod
    def cancel(leave):
        leave.status = 'cancelled'
        leave.save()
        return leave

    @staticmethod
    def delete(leave):
        leave.is_deleted = True
        leave.save()


class HRExpenseClaimService:
    @staticmethod
    def list(org, filters=None):
        qs = HRExpenseClaim.objects.filter(
            organization=org, is_deleted=False
        ).select_related('submitted_by', 'approved_by').prefetch_related('items')
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('user'):
                qs = qs.filter(submitted_by=filters['user'])
        return qs

    @staticmethod
    def my_claims(org, user):
        return HRExpenseClaim.objects.filter(
            organization=org, submitted_by=user, is_deleted=False
        ).prefetch_related('items')

    @staticmethod
    def get(pk, org):
        return get_object_or_404(HRExpenseClaim, id=pk, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        items_data = data.pop('items', [])
        data.pop('organization', None)
        data.pop('submitted_by', None)
        claim = HRExpenseClaim.objects.create(**data, organization=org, submitted_by=user)
        for item in items_data:
            HRExpenseItem.objects.create(claim=claim, **item)
        if items_data:
            claim.total_amount = sum(i.amount for i in claim.items.all())
            claim.save()
        return claim

    @staticmethod
    def update(claim, data):
        for k, v in data.items():
            setattr(claim, k, v)
        claim.save()
        return claim

    @staticmethod
    def submit(claim):
        claim.status = 'submitted'
        claim.submission_date = timezone.now().date()
        claim.save()
        return claim

    @staticmethod
    def approve(claim, user):
        claim.status = 'approved'
        claim.approved_by = user
        claim.approved_date = timezone.now().date()
        claim.save()
        return claim

    @staticmethod
    def reject(claim, user, notes=''):
        claim.status = 'rejected'
        claim.approved_by = user
        if notes:
            claim.notes = notes
        claim.save()
        return claim

    @staticmethod
    def delete(claim):
        claim.is_deleted = True
        claim.save()


class HRCaseService:
    @staticmethod
    def list(org, filters=None):
        qs = HRCase.objects.filter(
            organization=org, is_deleted=False
        ).select_related('raised_by', 'assigned_to')
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('type'):
                qs = qs.filter(case_type=filters['type'])
        return qs

    @staticmethod
    def get(pk, org):
        return get_object_or_404(HRCase, id=pk, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        data.pop('organization', None)
        data.pop('raised_by', None)
        return HRCase.objects.create(**data, organization=org, raised_by=user)

    @staticmethod
    def update(case, data):
        for k, v in data.items():
            setattr(case, k, v)
        case.save()
        return case

    @staticmethod
    def resolve(case, resolution):
        case.status = 'resolved'
        case.resolution = resolution
        case.resolved_at = timezone.now()
        case.save()
        return case

    @staticmethod
    def close(case):
        case.status = 'closed'
        case.save()
        return case

    @staticmethod
    def delete(case):
        case.is_deleted = True
        case.save()
