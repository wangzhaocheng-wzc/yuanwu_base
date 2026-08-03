from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase


class LegacyEnrollmentMigrationTests(TransactionTestCase):
    migrate_from = [("accounts", "0001_initial"), ("catalog", "0001_initial")]
    migrate_to = [("entitlements", "0001_initial")]

    def setUp(self):
        super().setUp()
        executor = MigrationExecutor(connection)
        executor.migrate(self.migrate_from)
        old_apps = executor.loader.project_state(self.migrate_from).apps

        User = old_apps.get_model("accounts", "User")
        Course = old_apps.get_model("catalog", "Course")
        Enrollment = old_apps.get_model("catalog", "Enrollment")
        user = User.objects.create(username="legacy", email="legacy@example.com", password="unused")
        course = Course.objects.create(title="历史课程", slug="legacy-course", is_published=True)
        enrollment = Enrollment.objects.create(
            user=user,
            course=course,
            source="live_batch",
            batch_key="legacy-batch-001",
        )
        self.legacy_enrollment_id = enrollment.id

        executor = MigrationExecutor(connection)
        executor.migrate(self.migrate_to)
        self.apps = executor.loader.project_state(self.migrate_to).apps

    def tearDown(self):
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())
        super().tearDown()

    def test_existing_enrollment_becomes_traceable_active_grant(self):
        Enrollment = self.apps.get_model("catalog", "Enrollment")
        CourseGrant = self.apps.get_model("entitlements", "CourseGrant")

        self.assertTrue(Enrollment.objects.filter(pk=self.legacy_enrollment_id).exists())
        grant = CourseGrant.objects.get(idempotency_key=f"legacy-enrollment:{self.legacy_enrollment_id}")
        self.assertEqual(grant.source_type, "live_batch")
        self.assertEqual(grant.source_reference, "legacy-batch-001")
        self.assertEqual(grant.status, "active")
        self.assertIsNone(grant.valid_until)

