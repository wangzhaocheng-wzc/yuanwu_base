from django.db import migrations


class Migration(migrations.Migration):
    """Reserved historical migration; course seed data is managed by an idempotent command."""

    dependencies = [("catalog", "0002_course_presentation_fields")]
    operations = []
