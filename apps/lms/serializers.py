from rest_framework import serializers
from .models import (
    LMSCategory, LMSCourse, LMSModule, LMSLesson,
    LMSEnrollment, LMSLessonProgress,
    LMSQuiz, LMSQuestion, LMSQuizAttempt,
    LMSCertificate, LMSPath, LMSPathCourse,
)


class LMSCategorySerializer(serializers.ModelSerializer):
    course_count = serializers.SerializerMethodField()

    class Meta:
        model = LMSCategory
        fields = ['id', 'name', 'slug', 'description', 'icon', 'color', 'order', 'is_active', 'course_count', 'created_at']

    def get_course_count(self, obj):
        return obj.courses.filter(is_deleted=False, status='published').count()


class LMSLessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = LMSLesson
        fields = ['id', 'title', 'order', 'content_type', 'content_url', 'content_text', 'duration_minutes', 'is_mandatory', 'created_at']


class LMSModuleSerializer(serializers.ModelSerializer):
    lessons = LMSLessonSerializer(many=True, read_only=True)

    class Meta:
        model = LMSModule
        fields = ['id', 'title', 'description', 'order', 'module_type', 'is_preview', 'lessons', 'created_at']


class LMSCourseListSerializer(serializers.ModelSerializer):
    category_name    = serializers.SerializerMethodField()
    enrollment_count = serializers.SerializerMethodField()
    created_by_name  = serializers.SerializerMethodField()

    class Meta:
        model = LMSCourse
        fields = [
            'id', 'name', 'slug', 'level', 'status', 'duration_hours',
            'is_free', 'price', 'thumbnail', 'tags', 'version',
            'category_name', 'enrollment_count', 'created_by_name', 'created_at', 'updated_at',
        ]

    def get_category_name(self, obj):
        return obj.category.name if obj.category else None

    def get_enrollment_count(self, obj):
        return obj.enrollments.count()

    def get_created_by_name(self, obj):
        if obj.created_by:
            return f'{obj.created_by.first_name} {obj.created_by.last_name}'.strip() or obj.created_by.email
        return None


class LMSCourseDetailSerializer(serializers.ModelSerializer):
    category_name    = serializers.SerializerMethodField()
    enrollment_count = serializers.SerializerMethodField()
    modules          = LMSModuleSerializer(many=True, read_only=True)
    created_by_name  = serializers.SerializerMethodField()

    class Meta:
        model = LMSCourse
        fields = [
            'id', 'name', 'slug', 'description', 'level', 'status',
            'duration_hours', 'is_free', 'price', 'thumbnail', 'tags',
            'prerequisites', 'version', 'category_name', 'enrollment_count',
            'modules', 'created_by_name', 'created_at', 'updated_at',
        ]

    def get_category_name(self, obj):
        return obj.category.name if obj.category else None

    def get_enrollment_count(self, obj):
        return obj.enrollments.count()

    def get_created_by_name(self, obj):
        if obj.created_by:
            return f'{obj.created_by.first_name} {obj.created_by.last_name}'.strip() or obj.created_by.email
        return None


class LMSEnrollmentSerializer(serializers.ModelSerializer):
    course_name  = serializers.SerializerMethodField()
    user_name    = serializers.SerializerMethodField()
    user_email   = serializers.SerializerMethodField()
    course_level = serializers.SerializerMethodField()
    course_thumbnail = serializers.SerializerMethodField()

    class Meta:
        model = LMSEnrollment
        fields = [
            'id', 'status', 'progress_percent',
            'enrolled_at', 'completed_at', 'last_accessed_at',
            'course_name', 'course_level', 'course_thumbnail',
            'user_name', 'user_email',
            'created_at', 'updated_at',
        ]

    def get_course_name(self, obj):
        return obj.course.name

    def get_course_level(self, obj):
        return obj.course.level

    def get_course_thumbnail(self, obj):
        return obj.course.thumbnail

    def get_user_name(self, obj):
        return f'{obj.user.first_name} {obj.user.last_name}'.strip() or obj.user.email

    def get_user_email(self, obj):
        return obj.user.email


class LMSQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = LMSQuestion
        fields = ['id', 'text', 'question_type', 'options', 'points', 'order', 'explanation']


class LMSQuizSerializer(serializers.ModelSerializer):
    questions          = LMSQuestionSerializer(many=True, read_only=True)
    question_count     = serializers.SerializerMethodField()
    total_points       = serializers.SerializerMethodField()

    class Meta:
        model = LMSQuiz
        fields = [
            'id', 'title', 'description', 'pass_score', 'time_limit_minutes',
            'max_attempts', 'randomize_questions', 'show_results', 'is_active',
            'questions', 'question_count', 'total_points', 'created_at',
        ]

    def get_question_count(self, obj):
        return obj.questions.count()

    def get_total_points(self, obj):
        return sum(q.points for q in obj.questions.all())


class LMSQuizAttemptSerializer(serializers.ModelSerializer):
    quiz_title    = serializers.SerializerMethodField()
    score_percent = serializers.SerializerMethodField()

    class Meta:
        model = LMSQuizAttempt
        fields = [
            'id', 'score', 'max_score', 'passed', 'answers',
            'started_at', 'submitted_at', 'quiz_title', 'score_percent',
        ]

    def get_quiz_title(self, obj):
        return obj.quiz.title

    def get_score_percent(self, obj):
        if obj.max_score == 0:
            return 0
        return round((obj.score / obj.max_score) * 100, 1)


class LMSCertificateSerializer(serializers.ModelSerializer):
    course_name = serializers.SerializerMethodField()
    user_name   = serializers.SerializerMethodField()
    user_email  = serializers.SerializerMethodField()

    class Meta:
        model = LMSCertificate
        fields = [
            'id', 'certificate_number', 'issued_at', 'expires_at',
            'course_name', 'user_name', 'user_email', 'template', 'created_at',
        ]

    def get_course_name(self, obj):
        return obj.course.name

    def get_user_name(self, obj):
        return f'{obj.user.first_name} {obj.user.last_name}'.strip() or obj.user.email

    def get_user_email(self, obj):
        return obj.user.email


class LMSPathCourseSerializer(serializers.ModelSerializer):
    course_name     = serializers.SerializerMethodField()
    course_level    = serializers.SerializerMethodField()
    course_duration = serializers.SerializerMethodField()

    class Meta:
        model = LMSPathCourse
        fields = ['id', 'order', 'is_required', 'course_name', 'course_level', 'course_duration']

    def get_course_name(self, obj):
        return obj.course.name

    def get_course_level(self, obj):
        return obj.course.level

    def get_course_duration(self, obj):
        return str(obj.course.duration_hours)


class LMSPathListSerializer(serializers.ModelSerializer):
    course_count = serializers.SerializerMethodField()

    class Meta:
        model = LMSPath
        fields = ['id', 'name', 'slug', 'description', 'status', 'course_count', 'created_at']

    def get_course_count(self, obj):
        return obj.path_courses.count()


class LMSPathDetailSerializer(serializers.ModelSerializer):
    path_courses = LMSPathCourseSerializer(many=True, read_only=True)

    class Meta:
        model = LMSPath
        fields = ['id', 'name', 'slug', 'description', 'status', 'path_courses', 'created_at', 'updated_at']
