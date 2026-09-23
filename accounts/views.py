"""
참조: 개발 기능 명세서 v2.0 13.3절(API 목록), 14.9절(관리자 화면), 11.1절
"""
from django.contrib.auth import authenticate, login, logout
from rest_framework import generics, permissions
from rest_framework.views import APIView

from common.exceptions import PermissionDeniedError
from common.permissions import IsAdmin
from common.response import success_response

from .models import Member
from .serializers import MemberRegisterSerializer, MemberSerializer, MemberStatusUpdateSerializer


class LoginView(APIView):
    """POST /api/auth/login/"""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        login_id = request.data.get("login_id")
        password = request.data.get("password")
        member = authenticate(request, login_id=login_id, password=password)
        if member is None:
            raise PermissionDeniedError("아이디 또는 비밀번호가 올바르지 않습니다.")
        login(request, member)
        return success_response(MemberSerializer(member).data)


class LogoutView(APIView):
    """POST /api/auth/logout/"""

    def post(self, request):
        logout(request)
        return success_response()


class MemberMeView(APIView):
    """
    GET /api/auth/me/ — 지금 로그인된 사용자가 누군지 확인.
    (기존 스켈레톤에 없던 엔드포인트 — WEB 프론트가 모든 페이지 헤더에서
    로그인 상태 표시·세션 만료 감지에 쓰고 있어서 새로 추가함)

    비로그인 상태면 401을 반환합니다. 프론트는 401을 "로그인 안 됨"으로 처리하도록
    이미 되어있어서, 굳이 200 + {"logged_in": false} 형태로 응답할 필요는 없습니다.
    """

    def get(self, request):
        if not request.user.is_authenticated:
            raise PermissionDeniedError("로그인이 필요합니다.")
        return success_response(MemberSerializer(request.user).data)


class MemberRegisterView(generics.CreateAPIView):
    """POST /api/auth/register/ — 14장 회원가입 화면"""

    queryset = Member.objects.all()
    serializer_class = MemberRegisterSerializer
    permission_classes = [permissions.AllowAny]


class AdminMemberListView(generics.ListAPIView):
    """GET /api/admin/members/ — 11.1절 회원 관리 목록"""

    queryset = Member.objects.all().order_by("-joined_at")
    serializer_class = MemberSerializer
    permission_classes = [IsAdmin]


class AdminMemberStatusUpdateView(APIView):
    """PATCH /api/admin/members/{id}/status/ — 11.1절"""

    permission_classes = [IsAdmin]

    def patch(self, request, member_id):
        member = Member.objects.get(pk=member_id)
        serializer = MemberStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        changed_fields = list(serializer.validated_data.keys())
        for field, value in serializer.validated_data.items():
            setattr(member, field, value)
        member.save(update_fields=changed_fields + ["updated_at"])
        return success_response(MemberSerializer(member).data)
