from django.db import migrations, models


LESSONS = [
    "AI办公时代与企业智能体认知",
    "WorkBuddy安装及功能介绍",
    "WorkBuddy 实战：经营数据分析与汇报 PPT生成",
    "WorkBuddy 实战：会议记录整理",
    "WorkBuddy 企业知识库与新人交接自动化实操手册",
    "AI 安全与复核实操手册",
    "Codex工具基础入门与桌面宠物实战",
    "Codex实战：资讯日报与文案助手实操",
]


def seed_workbuddy_course(apps, schema_editor):
    Course = apps.get_model("catalog", "Course")
    Lesson = apps.get_model("catalog", "Lesson")
    course, created = Course.objects.get_or_create(
        slug="workbuddy-enterprise-practice",
        defaults={
            "title": "WorkBuddy 企业实战课程",
            "summary": "面向企业非技术人员，使用 WorkBuddy 与 Codex 完成会议整理、经营分析、汇报 PPT、知识库和内容自动化实践。",
            "price_fen": 23900,
            "is_free": False,
            "is_published": True,
            "access_days": None,
            "estimated_duration_minutes": 1200,
        },
    )
    if created:
        course.seed_key = "workbuddy-v1"
        course.save(update_fields=("seed_key",))
    for order, title in enumerate(LESSONS, start=1):
        Lesson.objects.get_or_create(
            course=course,
            order=order,
            defaults={
                "title": title,
                "duration_seconds": 1200 if order == 1 else 0,
                "is_preview": order == 1,
                "is_published": True,
                "video_provider_id": "",
            },
        )


def remove_seeded_workbuddy_course(apps, schema_editor):
    Course = apps.get_model("catalog", "Course")
    Course.objects.filter(seed_key="workbuddy-v1").delete()


class Migration(migrations.Migration):
    dependencies = [("catalog", "0002_course_presentation_fields")]
    operations = [
        migrations.AddField(
            model_name="course",
            name="seed_key",
            field=models.CharField(
                blank=True,
                max_length=64,
                null=True,
                unique=True,
            ),
        ),
        migrations.RunPython(seed_workbuddy_course, remove_seeded_workbuddy_course),
    ]
