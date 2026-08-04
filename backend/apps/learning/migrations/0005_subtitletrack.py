import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("learning", "0004_practiceplan_practiceitem")]

    operations = [
        migrations.CreateModel(
            name="SubtitleTrack",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("language", models.CharField(max_length=16)),
                ("format", models.CharField(choices=[("srt", "SRT"), ("vtt", "VTT")], max_length=8)),
                ("asset_ref", models.CharField(max_length=255)),
                ("status", models.CharField(choices=[("pending", "待处理"), ("ready", "可用"), ("failed", "处理失败")], default="pending", max_length=16)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("lesson", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="subtitle_tracks", to="catalog.lesson")),
            ],
            options={
                "constraints": [models.UniqueConstraint(fields=("lesson", "language", "format"), name="unique_lesson_subtitle_track")],
            },
        )
    ]
