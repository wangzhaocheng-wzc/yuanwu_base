"""Celery application configuration for asynchronous platform work."""
from __future__ import absolute_import

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("yuanwu_course_replay")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
