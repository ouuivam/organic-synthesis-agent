from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("analyze/", views.analyze, name="analyze"),
    path("history/", views.history_list, name="history"),
    path("about/", views.about, name="about"),
    path("api/start/", views.api_start, name="api_start"),
    path("api/status/<str:job_id>/", views.api_status, name="api_status"),
    path("analyses/<str:aid>/", views.result, name="result"),
    path("analyses/<str:aid>/report.md", views.report_md, name="report_md"),
    path("analyses/<str:aid>/tree.png", views.tree_png, name="tree_png"),
]