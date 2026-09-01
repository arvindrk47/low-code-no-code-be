from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.text import slugify
from .models import (
    LMSCategory, LMSCourse, LMSModule, LMSLesson,
    LMSEnrollment, LMSLessonProgress,
    LMSQuiz, LMSQuestion, LMSQuizAttempt,
    LMSCertificate, LMSPath, LMSPathCourse,
)


class LMSCategoryService:
    @staticmethod
    def list(org):
        return LMSCategory.objects.filter(organization=org, is_active=True)

    @staticmethod
    def get(pk, org):
        return get_object_or_404(LMSCategory, id=pk, organization=org)

    @staticmethod
    def create(data, user, org):
        if not data.get('slug'):
            data['slug'] = slugify(data.get('name', ''))[:200]
        return LMSCategory.objects.create(**data, organization=org, created_by=user)

    @staticmethod
    def update(obj, data):
        for field, value in data.items():
            setattr(obj, field, value)
        obj.save()
        return obj

    @staticmethod
    def delete(obj):
        obj.is_active = False
        obj.save()


class LMSCourseService:
    @staticmethod
    def list(org, filters=None):
        qs = LMSCourse.objects.filter(organization=org, is_deleted=False).select_related('category', 'created_by')
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('level'):
                qs = qs.filter(level=filters['level'])
            if filters.get('category'):
                qs = qs.filter(category_id=filters['category'])
            if filters.get('search'):
                qs = qs.filter(name__icontains=filters['search'])
        return qs

    @staticmethod
    def get(pk, org):
        return get_object_or_404(LMSCourse, id=pk, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        if not data.get('slug'):
            base_slug = slugify(data.get('name', ''))[:280]
            slug = base_slug
            count = 1
            while LMSCourse.objects.filter(organization=org, slug=slug).exists():
                slug = f'{base_slug}-{count}'
                count += 1
            data['slug'] = slug
        return LMSCourse.objects.create(**data, organization=org, created_by=user, updated_by=user)

    @staticmethod
    def update(obj, data, user):
        for field, value in data.items():
            setattr(obj, field, value)
        obj.version += 1
        obj.updated_by = user
        obj.save()
        return obj

    @staticmethod
    def publish(obj, user):
        obj.status = 'published'
        obj.updated_by = user
        obj.save()
        return obj

    @staticmethod
    def archive(obj, user):
        obj.status = 'archived'
        obj.updated_by = user
        obj.save()
        return obj

    @staticmethod
    def delete(obj, user):
        obj.is_deleted = True
        obj.updated_by = user
        obj.save()


class LMSModuleService:
    @staticmethod
    def list(course):
        return LMSModule.objects.filter(course=course).prefetch_related('lessons')

    @staticmethod
    def get(pk, course):
        return get_object_or_404(LMSModule, id=pk, course=course)

    @staticmethod
    def create(data, course):
        return LMSModule.objects.create(**data, course=course)

    @staticmethod
    def update(obj, data):
        for field, value in data.items():
            setattr(obj, field, value)
        obj.save()
        return obj

    @staticmethod
    def delete(obj):
        obj.delete()


class LMSEnrollmentService:
    @staticmethod
    def list(org, filters=None):
        qs = LMSEnrollment.objects.filter(organization=org).select_related('user', 'course')
        if filters:
            if filters.get('user'):
                qs = qs.filter(user_id=filters['user'])
            if filters.get('course'):
                qs = qs.filter(course_id=filters['course'])
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
        return qs

    @staticmethod
    def my_enrollments(org, user):
        return LMSEnrollment.objects.filter(organization=org, user=user).select_related('course', 'course__category')

    @staticmethod
    def get(pk, org):
        return get_object_or_404(LMSEnrollment, id=pk, organization=org)

    @staticmethod
    def enroll(org, user, course_id):
        course = get_object_or_404(LMSCourse, id=course_id, organization=org, is_deleted=False)
        enrollment, created = LMSEnrollment.objects.get_or_create(
            user=user, course=course,
            defaults={'organization': org, 'status': 'active'}
        )
        if not created and enrollment.status in ('dropped', 'expired'):
            enrollment.status = 'active'
            enrollment.save()
        return enrollment, created

    @staticmethod
    def update_progress(enrollment, lesson_id, completed, time_spent=0):
        lesson = get_object_or_404(LMSLesson, id=lesson_id)
        progress, _ = LMSLessonProgress.objects.get_or_create(
            enrollment=enrollment, lesson=lesson
        )
        progress.completed = completed
        progress.time_spent_seconds += time_spent
        if completed and not progress.completed_at:
            progress.completed_at = timezone.now()
        progress.save()

        # Recalculate overall progress
        total_lessons = LMSLesson.objects.filter(
            module__course=enrollment.course, is_mandatory=True
        ).count()
        if total_lessons > 0:
            completed_count = LMSLessonProgress.objects.filter(
                enrollment=enrollment, completed=True,
                lesson__is_mandatory=True
            ).count()
            enrollment.progress_percent = int((completed_count / total_lessons) * 100)
        enrollment.last_accessed_at = timezone.now()
        enrollment.save()
        return enrollment

    @staticmethod
    def complete(enrollment):
        enrollment.status = 'completed'
        enrollment.progress_percent = 100
        enrollment.completed_at = timezone.now()
        enrollment.save()
        LMSCertificateService.issue(enrollment)
        return enrollment


class LMSQuizService:
    @staticmethod
    def list(course):
        return LMSQuiz.objects.filter(course=course, is_active=True).prefetch_related('questions')

    @staticmethod
    def get(pk):
        return get_object_or_404(LMSQuiz, id=pk, is_active=True)

    @staticmethod
    def start_attempt(enrollment, quiz_id):
        quiz = get_object_or_404(LMSQuiz, id=quiz_id)
        attempt_count = LMSQuizAttempt.objects.filter(
            enrollment=enrollment, quiz=quiz, submitted_at__isnull=False
        ).count()
        if attempt_count >= quiz.max_attempts:
            from rest_framework.exceptions import ValidationError
            raise ValidationError(f'Maximum attempts ({quiz.max_attempts}) reached.')
        total_points = sum(q.points for q in quiz.questions.all())
        attempt = LMSQuizAttempt.objects.create(
            enrollment=enrollment, quiz=quiz, max_score=total_points
        )
        return attempt

    @staticmethod
    def submit_attempt(attempt, answers):
        quiz = attempt.quiz
        questions = quiz.questions.all()
        score = 0
        for q in questions:
            user_answer = answers.get(str(q.id))
            if user_answer is not None:
                if q.question_type in ('mcq', 'true_false'):
                    if isinstance(user_answer, list):
                        if sorted(user_answer) == sorted(q.correct_answer):
                            score += q.points
                    else:
                        if [user_answer] == q.correct_answer or user_answer == q.correct_answer:
                            score += q.points
        pass_threshold = (quiz.pass_score / 100) * attempt.max_score
        attempt.score = score
        attempt.passed = score >= pass_threshold
        attempt.answers = answers
        attempt.submitted_at = timezone.now()
        attempt.save()
        return attempt


class LMSCertificateService:
    @staticmethod
    def list(org, user=None):
        qs = LMSCertificate.objects.filter(organization=org).select_related('user', 'course')
        if user:
            qs = qs.filter(user=user)
        return qs

    @staticmethod
    def get(pk, org):
        return get_object_or_404(LMSCertificate, id=pk, organization=org)

    @staticmethod
    def issue(enrollment):
        existing = LMSCertificate.objects.filter(enrollment=enrollment).first()
        if existing:
            return existing, False
        cert = LMSCertificate.objects.create(
            organization=enrollment.organization,
            enrollment=enrollment,
            user=enrollment.user,
            course=enrollment.course,
        )
        return cert, True


class LMSPathService:
    @staticmethod
    def list(org, filters=None):
        qs = LMSPath.objects.filter(organization=org, is_deleted=False)
        if filters and filters.get('status'):
            qs = qs.filter(status=filters['status'])
        return qs

    @staticmethod
    def get(pk, org):
        return get_object_or_404(LMSPath, id=pk, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        if not data.get('slug'):
            data['slug'] = slugify(data.get('name', ''))[:280]
        return LMSPath.objects.create(**data, organization=org, created_by=user)

    @staticmethod
    def update(obj, data, user):
        for field, value in data.items():
            setattr(obj, field, value)
        obj.save()
        return obj

    @staticmethod
    def delete(obj):
        obj.is_deleted = True
        obj.save()
