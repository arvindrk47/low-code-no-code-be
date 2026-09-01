from django.shortcuts import get_object_or_404
from .models import Vendor, PurchaseRequisition, PurchaseOrder, Budget, BudgetLineItem


class VendorService:
    @staticmethod
    def list(org, filters=None):
        qs = Vendor.objects.filter(organization=org, is_deleted=False)
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('category'):
                qs = qs.filter(category=filters['category'])
            if filters.get('search'):
                qs = qs.filter(name__icontains=filters['search'])
        return qs

    @staticmethod
    def get(pk, org):
        return get_object_or_404(Vendor, id=pk, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        return Vendor.objects.create(**data, organization=org, created_by=user)

    @staticmethod
    def update(vendor, data):
        for k, v in data.items():
            setattr(vendor, k, v)
        vendor.save()
        return vendor

    @staticmethod
    def delete(vendor):
        vendor.is_deleted = True
        vendor.save()


class PurchaseRequisitionService:
    @staticmethod
    def list(org, filters=None):
        qs = PurchaseRequisition.objects.filter(
            organization=org, is_deleted=False
        ).select_related('requester', 'approver')
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('user'):
                qs = qs.filter(requester=filters['user'])
        return qs

    @staticmethod
    def get(pk, org):
        return get_object_or_404(PurchaseRequisition, id=pk, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        data.pop('organization', None)
        data.pop('requester', None)
        return PurchaseRequisition.objects.create(**data, organization=org, requester=user)

    @staticmethod
    def update(pr, data):
        for k, v in data.items():
            setattr(pr, k, v)
        pr.save()
        return pr

    @staticmethod
    def submit(pr):
        pr.status = 'submitted'
        pr.save()
        return pr

    @staticmethod
    def approve(pr, user):
        pr.status = 'approved'
        pr.approver = user
        pr.save()
        return pr

    @staticmethod
    def reject(pr, user):
        pr.status = 'rejected'
        pr.approver = user
        pr.save()
        return pr

    @staticmethod
    def delete(pr):
        pr.is_deleted = True
        pr.save()


class PurchaseOrderService:
    @staticmethod
    def list(org, filters=None):
        qs = PurchaseOrder.objects.filter(
            organization=org, is_deleted=False
        ).select_related('vendor', 'requisition', 'created_by')
        if filters and filters.get('status'):
            qs = qs.filter(status=filters['status'])
        return qs

    @staticmethod
    def get(pk, org):
        return get_object_or_404(PurchaseOrder, id=pk, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        data.pop('organization', None)
        return PurchaseOrder.objects.create(**data, organization=org, created_by=user)

    @staticmethod
    def update(po, data):
        for k, v in data.items():
            setattr(po, k, v)
        po.save()
        return po

    @staticmethod
    def delete(po):
        po.is_deleted = True
        po.save()


class BudgetService:
    @staticmethod
    def list(org, filters=None):
        qs = Budget.objects.filter(organization=org, is_active=True).prefetch_related('line_items')
        if filters and filters.get('fiscal_year'):
            qs = qs.filter(fiscal_year=filters['fiscal_year'])
        if filters and filters.get('department'):
            qs = qs.filter(department__icontains=filters['department'])
        return qs

    @staticmethod
    def get(pk, org):
        return get_object_or_404(Budget, id=pk, organization=org)

    @staticmethod
    def create(data, user, org):
        return Budget.objects.create(**data, organization=org, created_by=user)

    @staticmethod
    def update(budget, data):
        for k, v in data.items():
            setattr(budget, k, v)
        budget.save()
        return budget
