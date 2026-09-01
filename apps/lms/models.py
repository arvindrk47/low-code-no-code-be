import uuid
import random
import string
from django.db import models
from apps.users.models import User, Organization


class LMSCategory(models.Model):
    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='lms_categories')
    name         = models.CharField(max_length=255)
    slug         = models.SlugField(max_length=200)
    description  = models.TextField(blank=True)
    icon         = models.CharField(max_length=50, blank=True)
    color        = models.CharField(max_length=20, default='#3B82F6')
    order        = models.IntegerField(default=0)
    is_active    = models.BooleanField(default=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)
    created_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_lms_categories')

    class Meta:
        db_table = 'lms_category'
        ordering = ['order', 'name']
        unique_together = [('organization', 'slug')]

    def __str__(self):
        return self.name


class LMSCourse(models.Model):
    STATUS_CHOICES = [('draft', 'Draft'), ('published', 'Published'), ('archived', 'Archived')]
    LEVEL_CHOICES  = [('beginner', 'Beginner'), ('intermediate', 'Intermediate'), ('advanced', 'Advanced')]

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='lms_courses')
    category     = models.ForeignKey(LMSCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='courses')
    name         = models.CharField(max_length=500)
    slug         = models.SlugField(max_length=300)
    description  = models.TextField(blank=True)
    thumbnail    = models.URLField(blank=True)
    level        = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='beginner')
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    duration_hours = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    is_free      = models.BooleanField(default=True)
    price        = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    version      = models.IntegerField(default=1)
    tags         = models.JSONField(default=list)
    prerequisites = models.JSONField(default=list)
    is_deleted   = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)
    created_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_lms_courses')
    updated_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_lms_courses')

    class Meta:
        db_table = 'lms_course'
        ordering = ['-created_at']
        unique_together = [('organization', 'slug')]

    def __str__(self):
        return self.name


class LMSModule(models.Model):
    MODULE_TYPES = [('video', 'Video'), ('document', 'Document'), ('quiz', 'Quiz'), ('scorm', 'SCORM')]

    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course      = models.ForeignKey(LMSCourse, on_delete=models.CASCADE, related_name='modules')
    title       = models.CharField(max_length=500)
    description = models.TextField(blank=True)
    order       = models.IntegerField(default=0)
    module_type = models.CharField(max_length=20, choices=MODULE_TYPES, default='video')
    is_preview  = models.BooleanField(default=False)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'lms_module'
        ordering = ['order']

    def __str__(self):
        return self.title


class LMSLesson(models.Model):
    CONTENT_TYPES = [('video', 'Video'), ('text', 'Text'), ('file', 'File'), ('link', 'External Link')]

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    module       = models.ForeignKey(LMSModule, on_delete=models.CASCADE, related_name='lessons')
    title        = models.CharField(max_length=500)
    order        = models.IntegerField(default=0)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES, default='video')
    content_url  = models.URLField(blank=True)
    content_text = models.TextField(blank=True)
    duration_minutes = models.IntegerField(default=0)
    is_mandatory = models.BooleanField(default=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'lms_lesson'
        ordering = ['order']

    def __str__(self):
        return self.title


class LMSEnrollment(models.Model):
    STATUS_CHOICES = [('active', 'Active'), ('completed', 'Completed'), ('dropped', 'Dropped'), ('expired', 'Expired')]

    id               = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization     = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='lms_enrollments')
    user             = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lms_enrollments')
    course           = models.ForeignKey(LMSCourse, on_delete=models.CASCADE, related_name='enrollments')
    status           = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    progress_percent = models.IntegerField(default=0)
    enrolled_at      = models.DateTimeField(auto_now_add=True)
    completed_at     = models.DateTimeField(null=True, blank=True)
    last_accessed_at = models.DateTimeField(null=True, blank=True)
    created_at       = models.DateTimeField(auto_now_add=True)
    updated_at       = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'lms_enrollment'
        unique_together = [('user', 'course')]
        ordering = ['-enrolled_at']

    def __str__(self):
        return f'{self.user} -> {self.course}'


class LMSLessonProgress(models.Model):
    id                = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    enrollment        = models.ForeignKey(LMSEnrollment, on_delete=models.CASCADE, related_name='lesson_progress')
    lesson            = models.ForeignKey(LMSLesson, on_delete=models.CASCADE, related_name='progress_records')
    completed         = models.BooleanField(default=False)
    time_spent_seconds = models.IntegerField(default=0)
    completed_at      = models.DateTimeField(null=True, blank=True)
    created_at        = models.DateTimeField(auto_now_add=True)
    updated_at        = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'lms_lesson_progress'
        unique_together = [('enrollment', 'lesson')]


class LMSQuiz(models.Model):
    id                  = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course              = models.ForeignKey(LMSCourse, on_delete=models.CASCADE, related_name='quizzes')
    module              = models.ForeignKey(LMSModule, on_delete=models.SET_NULL, null=True, blank=True, related_name='quizzes')
    title               = models.CharField(max_length=500)
    description         = models.TextField(blank=True)
    pass_score          = models.IntegerField(default=70)
    time_limit_minutes  = models.IntegerField(null=True, blank=True)
    max_attempts        = models.IntegerField(default=3)
    randomize_questions = models.BooleanField(default=False)
    show_results        = models.BooleanField(default=True)
    is_active           = models.BooleanField(default=True)
    created_at          = models.DateTimeField(auto_now_add=True)
    updated_at          = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'lms_quiz'

    def __str__(self):
        return self.title


class LMSQuestion(models.Model):
    QUESTION_TYPES = [('mcq', 'Multiple Choice'), ('true_false', 'True/False'), ('short', 'Short Answer')]

    id             = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quiz           = models.ForeignKey(LMSQuiz, on_delete=models.CASCADE, related_name='questions')
    text           = models.TextField()
    question_type  = models.CharField(max_length=20, choices=QUESTION_TYPES, default='mcq')
    options        = models.JSONField(default=list)
    correct_answer = models.JSONField(default=list)
    points         = models.IntegerField(default=1)
    explanation    = models.TextField(blank=True)
    order          = models.IntegerField(default=0)
    created_at     = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'lms_question'
        ordering = ['order']

    def __str__(self):
        return self.text[:80]


class LMSQuizAttempt(models.Model):
    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    enrollment   = models.ForeignKey(LMSEnrollment, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz         = models.ForeignKey(LMSQuiz, on_delete=models.CASCADE, related_name='attempts')
    score        = models.IntegerField(default=0)
    max_score    = models.IntegerField(default=0)
    passed       = models.BooleanField(default=False)
    answers      = models.JSONField(default=dict)
    started_at   = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'lms_quiz_attempt'
        ordering = ['-started_at']


class LMSCertificate(models.Model):
    id                 = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization       = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='lms_certificates')
    enrollment         = models.ForeignKey(LMSEnrollment, on_delete=models.CASCADE, related_name='certificates')
    user               = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lms_certificates')
    course             = models.ForeignKey(LMSCourse, on_delete=models.CASCADE, related_name='certificates')
    certificate_number = models.CharField(max_length=30, unique=True, blank=True)
    issued_at          = models.DateTimeField(auto_now_add=True)
    expires_at         = models.DateTimeField(null=True, blank=True)
    template           = models.JSONField(default=dict)
    created_at         = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'lms_certificate'
        ordering = ['-issued_at']

    def save(self, *args, **kwargs):
        if not self.certificate_number:
            self.certificate_number = 'CERT-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        super().save(*args, **kwargs)

    def __str__(self):
        return self.certificate_number


class LMSPath(models.Model):
    STATUS_CHOICES = [('draft', 'Draft'), ('published', 'Published'), ('archived', 'Archived')]

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='lms_paths')
    name         = models.CharField(max_length=500)
    slug         = models.SlugField(max_length=300)
    description  = models.TextField(blank=True)
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    is_deleted   = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)
    created_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_lms_paths')

    class Meta:
        db_table = 'lms_path'
        ordering = ['-created_at']
        unique_together = [('organization', 'slug')]

    def __str__(self):
        return self.name


class LMSPathCourse(models.Model):
    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    path        = models.ForeignKey(LMSPath, on_delete=models.CASCADE, related_name='path_courses')
    course      = models.ForeignKey(LMSCourse, on_delete=models.CASCADE, related_name='path_memberships')
    order       = models.IntegerField(default=0)
    is_required = models.BooleanField(default=True)

    class Meta:
        db_table = 'lms_path_course'
        ordering = ['order']
        unique_together = [('path', 'course')]
