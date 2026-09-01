from rest_framework.test import APITestCase
from rest_framework import status
from .helpers import setup_user_org, authenticate


class LMSCategoryTests(APITestCase):
    def setUp(self):
        self.user, self.org = setup_user_org('lms@example.com', org_name='LMS Org')
        authenticate(self.client, 'lms@example.com')

    def test_create_category(self):
        res = self.client.post('/api/v1/lms/categories/', {
            'name': 'Technology',
            'slug': 'technology',
            'description': 'Tech courses',
        })
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

    def test_list_categories(self):
        res = self.client.get('/api/v1/lms/categories/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)


class LMSCourseTests(APITestCase):
    def setUp(self):
        self.user, self.org = setup_user_org('lmscourse@example.com', org_name='LMS Course Org')
        authenticate(self.client, 'lmscourse@example.com')

    def _create_course(self, name='Test Course', slug='test-course'):
        return self.client.post('/api/v1/lms/courses/', {
            'name': name,
            'slug': slug,
            'description': 'A test course',
            'level': 'beginner',
            'duration_hours': 5,
        })

    def test_create_course(self):
        res = self._create_course()
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data['status'], 'draft')

    def test_list_courses(self):
        res = self.client.get('/api/v1/lms/courses/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_get_course_detail(self):
        create_res = self._create_course('Detail Course', 'detail-course')
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        course_id = create_res.data['id']
        res = self.client.get(f'/api/v1/lms/courses/{course_id}/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['name'], 'Detail Course')

    def test_publish_course(self):
        create_res = self._create_course('Publish Course', 'publish-course')
        course_id = create_res.data['id']
        res = self.client.post(f'/api/v1/lms/courses/{course_id}/publish/')
        self.assertIn(res.status_code, [status.HTTP_200_OK, status.HTTP_201_CREATED])

    def test_filter_courses_by_level(self):
        res = self.client.get('/api/v1/lms/courses/?level=beginner')
        self.assertEqual(res.status_code, status.HTTP_200_OK)


class LMSEnrollmentTests(APITestCase):
    def setUp(self):
        self.user, self.org = setup_user_org('lmsenroll@example.com', org_name='LMS Enroll Org')
        authenticate(self.client, 'lmsenroll@example.com')
        # Create and publish a course to enroll in
        course_res = self.client.post('/api/v1/lms/courses/', {
            'name': 'Enroll Course', 'slug': 'enroll-course',
            'level': 'beginner', 'duration_hours': 3,
        })
        if course_res.status_code == 201:
            self.course_id = course_res.data['id']
            self.client.post(f'/api/v1/lms/courses/{self.course_id}/publish/')
        else:
            self.course_id = None

    def test_my_enrollments(self):
        res = self.client.get('/api/v1/lms/enrollments/my/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_enroll_in_course(self):
        if not self.course_id:
            self.skipTest('Course creation failed in setUp')
        res = self.client.post('/api/v1/lms/enrollments/', {'course': self.course_id})
        self.assertIn(res.status_code, [status.HTTP_201_CREATED, status.HTTP_200_OK])

    def test_list_certificates(self):
        res = self.client.get('/api/v1/lms/certificates/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_list_paths(self):
        res = self.client.get('/api/v1/lms/paths/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_lms_dashboard(self):
        res = self.client.get('/api/v1/lms/dashboard/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
