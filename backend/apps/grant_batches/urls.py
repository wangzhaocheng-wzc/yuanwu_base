from django.urls import path

from .views import GrantBatchExecuteView, GrantBatchPreviewView, GrantBatchRevokeView
from .views import GrantBatchDetailView, GrantBatchListView
from .views import OperationsCourseListView, OperationsGrantListView, OperationsLearnerListView
from .views import GrantBatchTemplateView
from .views import ManualGrantListCreateView, ManualGrantRevokeView


urlpatterns = [
    path("ops/grant-batches/preview/", GrantBatchPreviewView.as_view(), name="ops-grant-batch-preview"),
    path("ops/grant-batches/preview", GrantBatchPreviewView.as_view()),
    path("ops/grant-batches/template/", GrantBatchTemplateView.as_view(), name="ops-grant-batch-template"),
    path("ops/grant-batches/template", GrantBatchTemplateView.as_view()),
    path("ops/grant-batches/", GrantBatchListView.as_view(), name="ops-grant-batch-list"),
    path("ops/grant-batches", GrantBatchListView.as_view()),
    path("ops/grant-batches/<int:batch_id>/", GrantBatchDetailView.as_view(), name="ops-grant-batch-detail"),
    path("ops/grant-batches/<int:batch_id>", GrantBatchDetailView.as_view()),
    path("ops/grant-batches/<int:batch_id>/execute/", GrantBatchExecuteView.as_view(), name="ops-grant-batch-execute"),
    path("ops/grant-batches/<int:batch_id>/execute", GrantBatchExecuteView.as_view()),
    path("ops/grant-batches/<int:batch_id>/revoke/", GrantBatchRevokeView.as_view(), name="ops-grant-batch-revoke"),
    path("ops/grant-batches/<int:batch_id>/revoke", GrantBatchRevokeView.as_view()),
    path("ops/courses/", OperationsCourseListView.as_view(), name="ops-course-list"),
    path("ops/courses", OperationsCourseListView.as_view()),
    path("ops/learners/", OperationsLearnerListView.as_view(), name="ops-learner-list"),
    path("ops/learners", OperationsLearnerListView.as_view()),
    path("ops/grants/", OperationsGrantListView.as_view(), name="ops-grant-list"),
    path("ops/grants", OperationsGrantListView.as_view()),
    path("ops/manual-grants/", ManualGrantListCreateView.as_view(), name="ops-manual-grant-list-create"),
    path("ops/manual-grants", ManualGrantListCreateView.as_view()),
    path("ops/manual-grants/<int:grant_id>/revoke/", ManualGrantRevokeView.as_view(), name="ops-manual-grant-revoke"),
    path("ops/manual-grants/<int:grant_id>/revoke", ManualGrantRevokeView.as_view()),
]
