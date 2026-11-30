from django.urls import path
from .views import ReportSummaryAPIView

urlpatterns = [
    path(
        'reports/summary/',
        ReportSummaryAPIView.as_view(),
        name='reports-summary'
    ),
]