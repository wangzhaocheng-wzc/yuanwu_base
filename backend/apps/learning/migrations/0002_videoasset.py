import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("learning", "0001_initial")]

    operations = [
        migrations.CreateModel(
            name="VideoAsset",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("provider", models.CharField(max_length=32)),
                ("provider_media_id", models.CharField(max_length=255)),
                ("transcode_status", models.CharField(choices=[("pending", "待处理"), ("processing", "转码中"), ("ready", "可播放"), ("failed", "处理失败")], default="pending", max_length=16)),
                ("duration_seconds", models.PositiveIntegerField(default=0)),
                ("published_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("lesson", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="video_asset", to="catalog.lesson")),
            ],
            options={
                "constraints": [models.UniqueConstraint(fields=("provider", "provider_media_id"), name="unique_video_provider_media")],
            },
        )
    ]
