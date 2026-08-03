from celery import shared_task

from .services import expire_pending_grants


@shared_task
def expire_pending_course_grants():
    return expire_pending_grants()
