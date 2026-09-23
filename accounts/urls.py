from django.urls import path

from . import views

urlpatterns = [
    path("auth/login/", views.LoginView.as_view(), name="auth-login"),
    path("auth/logout/", views.LogoutView.as_view(), name="auth-logout"),
    path("auth/me/", views.MemberMeView.as_view(), name="auth-me"),  # 새로 추가
    path("auth/register/", views.MemberRegisterView.as_view(), name="auth-register"),
    path("admin/members/", views.AdminMemberListView.as_view(), name="admin-member-list"),
    path(
        "admin/members/<int:member_id>/status/",
        views.AdminMemberStatusUpdateView.as_view(),
        name="admin-member-status-update",
    ),
]
