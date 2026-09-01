from django.urls import path
from .views import (
    LMSCategoryListView, LMSCategoryDetailView,
    LMSCourseListView, LMSCourseDetailView,
    LMSCoursePublishView, LMSCourseArchiveView,
    LMSModuleListView, LMSModuleDetailView,
    LMSEnrollmentListView, LMSMyEnrollmentsView,
    LMSEnrollmentProgressView, LMSEnrollmentCompleteView,
    LMSCourseQuizListView, LMSQuizDetailView,
    LMSQuizAttemptView, LMSAttemptSubmitView,
    LMSCertificateListView, LMSCertificateDetailView,
    LMSPathListView, LMSPathDetailView,
    LMSDashboardView, LMSAdminReportsView,
)

urlpatterns = [
    # Categories
    path('lms/categories/', LMSCategoryListView.as_view()),
    path('lms/categories/<uuid:pk>/', LMSCategoryDetailView.as_view()),

    # Courses
    path('lms/courses/', LMSCourseListView.as_view()),
    path('lms/courses/<uuid:course_id>/', LMSCourseDetailView.as_view()),
    path('lms/courses/<uuid:course_id>/publish/', LMSCoursePublishView.as_view()),
    path('lms/courses/<uuid:course_id>/archive/', LMSCourseArchiveView.as_view()),
    path('lms/courses/<uuid:course_id>/modules/', LMSModuleListView.as_view()),
    path('lms/courses/<uuid:course_id>/modules/<uuid:module_id>/', LMSModuleDetailView.as_view()),
    path('lms/courses/<uuid:course_id>/quizzes/', LMSCourseQuizListView.as_view()),

    # Enrollments
    path('lms/enrollments/', LMSEnrollmentListView.as_view()),
    path('lms/enrollments/my/', LMSMyEnrollmentsView.as_view()),
    path('lms/enrollments/<uuid:pk>/progress/', LMSEnrollmentProgressView.as_view()),
    path('lms/enrollments/<uuid:pk>/complete/', LMSEnrollmentCompleteView.as_view()),

    # Quizzes
    path('lms/quizzes/<uuid:quiz_id>/', LMSQuizDetailView.as_view()),
    path('lms/quizzes/<uuid:quiz_id>/attempt/', LMSQuizAttemptView.as_view()),
    path('lms/attempts/<uuid:attempt_id>/submit/', LMSAttemptSubmitView.as_view()),

    # Certificates
    path('lms/certificates/', LMSCertificateListView.as_view()),
    path('lms/certificates/<uuid:pk>/', LMSCertificateDetailView.as_view()),

    # Paths
    path('lms/paths/', LMSPathListView.as_view()),
    path('lms/paths/<uuid:pk>/', LMSPathDetailView.as_view()),

    # Dashboard & Admin
    path('lms/dashboard/', LMSDashboardView.as_view()),
    path('lms/admin/reports/', LMSAdminReportsView.as_view()),
]
