from django.core.management.base import BaseCommand

from apps.entitlements.services import expire_pending_grants


class Command(BaseCommand):
    help = "将超过认领窗口的待认领课程授权标记为已过期。"

    def handle(self, *args, **options):
        expired_count = expire_pending_grants()
        self.stdout.write(f"已标记 {expired_count} 条过期待认领授权。")
