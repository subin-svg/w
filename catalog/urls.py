from django.urls import path

from . import views

urlpatterns = [
    path("performances/", views.PerformanceListView.as_view(), name="performance-list"),
    path("performances/popular/", views.PopularPerformanceListView.as_view(), name="performance-popular-list"),
    path("performances/<int:performance_id>/", views.PerformanceDetailView.as_view(), name="performance-detail"),
    path(
        "performances/<int:performance_id>/schedules/",
        views.PerformanceScheduleListView.as_view(),
        name="performance-schedule-list",
    ),
    path("schedules/<int:schedule_id>/seats/", views.ScheduleSeatListView.as_view(), name="schedule-seat-list"),
    path("seats/<int:seat_id>/hold/", views.SeatHoldView.as_view(), name="seat-hold"),
    path("admin/performances/", views.AdminPerformanceCreateView.as_view(), name="admin-performance-create"),
    path(
        "admin/performances/<int:performance_id>/",
        views.AdminPerformanceUpdateView.as_view(),
        name="admin-performance-update",
    ),
]
