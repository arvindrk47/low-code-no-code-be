from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from apps.users.models import Organization, OrganizationMember
from .services import (
    LMSCategoryService, LMSCourseService, LMSModuleService,
    LMSEnrollmentService, LMSQuizService,
    LMSCertificateService, LMSPathService,
)
from .serializers import (
    LMSCategorySerializer,
    LMSCourseListSerializer, LMSCourseDetailSerializer,
    LMSModuleSerializer, LMSLessonSerializer,
    LMSEnrollmentSerializer,
    LMSQuizSerializer, LMSQuizAttemptSerializer,
    LMSCertificateSerializer,
    LMSPathListSerializer, LMSPathDetailSerializer,
)
from .models import (
    LMSCourse, LMSModule, LMSLesson, LMSEnrollment, LMSQuiz,
    LMSQuizAttempt, LMSCertificate, LMSPath,
)


def _get_org(request):
    org_id = request.query_params.get('org') or request.data.get('organization')
    if not org_id:
        member = OrganizationMember.objects.filter(user=request.user, is_active=True).select_related('organization').first()
        if not member:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('No active organization found.')
        return member.organization
    return get_object_or_404(Organization, id=org_id, is_active=True)


# ─── Categories ───────────────────────────────────────────────────────────────

class LMSCategoryListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        data = LMSCategoryService.list(org)
        return Response(LMSCategorySerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = LMSCategorySerializer(data=request.data)
        if s.is_valid():
            obj = LMSCategoryService.create(s.validated_data, request.user, org)
            return Response(LMSCategorySerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class LMSCategoryDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        org = _get_org(request)
        obj = LMSCategoryService.get(pk, org)
        return Response(LMSCategorySerializer(obj).data)

    def put(self, request, pk):
        org = _get_org(request)
        obj = LMSCategoryService.get(pk, org)
        s = LMSCategorySerializer(obj, data=request.data, partial=True)
        if s.is_valid():
            obj = LMSCategoryService.update(obj, s.validated_data)
            return Response(LMSCategorySerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        org = _get_org(request)
        obj = LMSCategoryService.get(pk, org)
        LMSCategoryService.delete(obj)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Courses ──────────────────────────────────────────────────────────────────

class LMSCourseListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {
            'status': request.query_params.get('status'),
            'level': request.query_params.get('level'),
            'category': request.query_params.get('category'),
            'search': request.query_params.get('search'),
        }
        data = LMSCourseService.list(org, filters)
        return Response(LMSCourseListSerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = LMSCourseListSerializer(data=request.data)
        if s.is_valid():
            obj = LMSCourseService.create(s.validated_data, request.user, org)
            return Response(LMSCourseDetailSerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class LMSCourseDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, course_id):
        org = _get_org(request)
        obj = LMSCourseService.get(course_id, org)
        return Response(LMSCourseDetailSerializer(obj).data)

    def put(self, request, course_id):
        org = _get_org(request)
        obj = LMSCourseService.get(course_id, org)
        s = LMSCourseDetailSerializer(obj, data=request.data, partial=True)
        if s.is_valid():
            obj = LMSCourseService.update(obj, s.validated_data, request.user)
            return Response(LMSCourseDetailSerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, course_id):
        org = _get_org(request)
        obj = LMSCourseService.get(course_id, org)
        LMSCourseService.delete(obj, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class LMSCoursePublishView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, course_id):
        org = _get_org(request)
        obj = LMSCourseService.get(course_id, org)
        obj = LMSCourseService.publish(obj, request.user)
        return Response(LMSCourseDetailSerializer(obj).data)


class LMSCourseArchiveView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, course_id):
        org = _get_org(request)
        obj = LMSCourseService.get(course_id, org)
        obj = LMSCourseService.archive(obj, request.user)
        return Response(LMSCourseDetailSerializer(obj).data)


# ─── Modules ──────────────────────────────────────────────────────────────────

class LMSModuleListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, course_id):
        org = _get_org(request)
        course = LMSCourseService.get(course_id, org)
        modules = LMSModuleService.list(course)
        return Response(LMSModuleSerializer(modules, many=True).data)

    def post(self, request, course_id):
        org = _get_org(request)
        course = LMSCourseService.get(course_id, org)
        s = LMSModuleSerializer(data=request.data)
        if s.is_valid():
            obj = LMSModuleService.create(s.validated_data, course)
            return Response(LMSModuleSerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class LMSModuleDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, course_id, module_id):
        org = _get_org(request)
        course = LMSCourseService.get(course_id, org)
        obj = LMSModuleService.get(module_id, course)
        return Response(LMSModuleSerializer(obj).data)

    def put(self, request, course_id, module_id):
        org = _get_org(request)
        course = LMSCourseService.get(course_id, org)
        obj = LMSModuleService.get(module_id, course)
        s = LMSModuleSerializer(obj, data=request.data, partial=True)
        if s.is_valid():
            obj = LMSModuleService.update(obj, s.validated_data)
            return Response(LMSModuleSerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, course_id, module_id):
        org = _get_org(request)
        course = LMSCourseService.get(course_id, org)
        obj = LMSModuleService.get(module_id, course)
        LMSModuleService.delete(obj)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Enrollments ──────────────────────────────────────────────────────────────

class LMSEnrollmentListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {
            'status': request.query_params.get('status'),
            'course': request.query_params.get('course'),
        }
        data = LMSEnrollmentService.list(org, filters)
        return Response(LMSEnrollmentSerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        course_id = request.data.get('course')
        if not course_id:
            return Response({'detail': 'course is required.'}, status=status.HTTP_400_BAD_REQUEST)
        enrollment, created = LMSEnrollmentService.enroll(org, request.user, course_id)
        return Response(LMSEnrollmentSerializer(enrollment).data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class LMSMyEnrollmentsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        data = LMSEnrollmentService.my_enrollments(org, request.user)
        return Response(LMSEnrollmentSerializer(data, many=True).data)


class LMSEnrollmentProgressView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        org = _get_org(request)
        enrollment = LMSEnrollmentService.get(pk, org)
        lesson_id = request.data.get('lesson_id')
        completed = request.data.get('completed', False)
        time_spent = request.data.get('time_spent_seconds', 0)
        if not lesson_id:
            return Response({'detail': 'lesson_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
        enrollment = LMSEnrollmentService.update_progress(enrollment, lesson_id, completed, time_spent)
        return Response(LMSEnrollmentSerializer(enrollment).data)


class LMSEnrollmentCompleteView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        org = _get_org(request)
        enrollment = LMSEnrollmentService.get(pk, org)
        enrollment = LMSEnrollmentService.complete(enrollment)
        return Response(LMSEnrollmentSerializer(enrollment).data)


# ─── Quizzes ──────────────────────────────────────────────────────────────────

class LMSCourseQuizListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, course_id):
        org = _get_org(request)
        course = LMSCourseService.get(course_id, org)
        quizzes = LMSQuizService.list(course)
        return Response(LMSQuizSerializer(quizzes, many=True).data)


class LMSQuizDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, quiz_id):
        quiz = LMSQuizService.get(quiz_id)
        return Response(LMSQuizSerializer(quiz).data)


class LMSQuizAttemptView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, quiz_id):
        org = _get_org(request)
        enrollment_id = request.data.get('enrollment_id')
        enrollment = get_object_or_404(LMSEnrollment, id=enrollment_id, organization=org)
        try:
            attempt = LMSQuizService.start_attempt(enrollment, quiz_id)
        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(LMSQuizAttemptSerializer(attempt).data, status=status.HTTP_201_CREATED)


class LMSAttemptSubmitView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, attempt_id):
        attempt = get_object_or_404(LMSQuizAttempt, id=attempt_id)
        if attempt.submitted_at:
            return Response({'detail': 'Attempt already submitted.'}, status=status.HTTP_400_BAD_REQUEST)
        answers = request.data.get('answers', {})
        attempt = LMSQuizService.submit_attempt(attempt, answers)
        return Response(LMSQuizAttemptSerializer(attempt).data)


# ─── Certificates ─────────────────────────────────────────────────────────────

class LMSCertificateListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        user_filter = request.query_params.get('my') == 'true'
        user = request.user if user_filter else None
        data = LMSCertificateService.list(org, user)
        return Response(LMSCertificateSerializer(data, many=True).data)


class LMSCertificateDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        org = _get_org(request)
        obj = LMSCertificateService.get(pk, org)
        return Response(LMSCertificateSerializer(obj).data)


# ─── Paths ────────────────────────────────────────────────────────────────────

class LMSPathListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {'status': request.query_params.get('status')}
        data = LMSPathService.list(org, filters)
        return Response(LMSPathListSerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = LMSPathListSerializer(data=request.data)
        if s.is_valid():
            obj = LMSPathService.create(s.validated_data, request.user, org)
            return Response(LMSPathDetailSerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class LMSPathDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        org = _get_org(request)
        obj = LMSPathService.get(pk, org)
        return Response(LMSPathDetailSerializer(obj).data)

    def put(self, request, pk):
        org = _get_org(request)
        obj = LMSPathService.get(pk, org)
        s = LMSPathDetailSerializer(obj, data=request.data, partial=True)
        if s.is_valid():
            obj = LMSPathService.update(obj, s.validated_data, request.user)
            return Response(LMSPathDetailSerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        org = _get_org(request)
        obj = LMSPathService.get(pk, org)
        LMSPathService.delete(obj)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Dashboard & Reports ──────────────────────────────────────────────────────

class LMSDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        user = request.user

        total_courses = LMSCourse.objects.filter(organization=org, is_deleted=False, status='published').count()
        my_enrollments = LMSEnrollment.objects.filter(organization=org, user=user)
        completed_count = my_enrollments.filter(status='completed').count()
        in_progress = my_enrollments.filter(status='active')
        certificates_count = LMSCertificate.objects.filter(organization=org, user=user).count()
        recent_enrollments = LMSEnrollmentSerializer(
            my_enrollments.order_by('-enrolled_at')[:5], many=True
        ).data

        return Response({
            'total_courses': total_courses,
            'my_enrollments': my_enrollments.count(),
            'completed_count': completed_count,
            'in_progress_count': in_progress.count(),
            'certificates_count': certificates_count,
            'recent_enrollments': recent_enrollments,
        })


class LMSAdminReportsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        from django.db.models import Count, Avg

        courses = LMSCourse.objects.filter(organization=org, is_deleted=False, status='published').annotate(
            enrolled=Count('enrollments'),
            completed=Count('enrollments', filter=__import__('django.db.models', fromlist=['Q']).Q(enrollments__status='completed')),
        ).values('id', 'name', 'level', 'enrolled', 'completed')

        categories = LMSCategory.objects.filter(organization=org, is_active=True).annotate(
            course_count=Count('courses'),
        ).values('id', 'name', 'course_count')

        total_enrollments = LMSEnrollment.objects.filter(organization=org).count()
        total_completed = LMSEnrollment.objects.filter(organization=org, status='completed').count()
        completion_rate = round((total_completed / total_enrollments * 100), 1) if total_enrollments else 0

        return Response({
            'courses': list(courses),
            'categories': list(categories),
            'total_enrollments': total_enrollments,
            'total_completed': total_completed,
            'completion_rate': completion_rate,
        })
