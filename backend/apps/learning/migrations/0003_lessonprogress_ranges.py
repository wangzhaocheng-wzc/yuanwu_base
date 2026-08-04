from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("learning", "0002_videoasset")]

    operations = [
        migrations.AddField(
            model_name="lessonprogress",
            name="completion_ratio",
            field=models.DecimalField(decimal_places=2, default=0, max_digits=5),
        ),
        migrations.AddField(
            model_name="lessonprogress",
            name="last_position_seconds",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="lessonprogress",
            name="watched_ranges",
            field=models.JSONField(default=list),
        ),
    ]
