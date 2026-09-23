"""
참조: 14.1~14.3절(공연 목록/상세/좌석 선택 화면)
"""
from datetime import date

from django.db.models import Count
from django.utils import timezone
from rest_framework import generics, permissions
from rest_framework.views import APIView

from common.permissions import IsAdmin
from common.response import success_response

from . import services
from .models import Performance, PerformanceSchedule, PerformanceStatus, Seat
from .serializers import (
    PerformanceDetailSerializer,
    PerformanceListSerializer,
    PerformanceScheduleSerializer,
    PopularPerformanceSerializer,
    SeatSerializer,
)

WEEKDAYS_KO = ["월", "화", "수", "목", "금", "토", "일"]


def _format_date_ko(d):
    return f"{d.year}.{d.month:02d}.{d.day:02d}({WEEKDAYS_KO[d.weekday()]})"


class PerformanceListView(generics.ListAPIView):
    """GET /api/performances/ — 14.1절"""

    serializer_class = PerformanceListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Performance.objects.all()
        status_param = self.request.query_params.get("status")
        if status_param:
            qs = qs.filter(performance_status=status_param)
        return qs


class PerformanceDetailView(generics.RetrieveAPIView):
    """GET /api/performances/{id}/ — 14.2절"""

    queryset = Performance.objects.all()
    serializer_class = PerformanceDetailSerializer
    lookup_url_kwarg = "performance_id"
    lookup_field = "performance_id"
    permission_classes = [permissions.AllowAny]


class PerformanceScheduleListView(generics.ListAPIView):
    """GET /api/performances/{id}/schedules/ — 14.2절"""

    serializer_class = PerformanceScheduleSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return PerformanceSchedule.objects.filter(performance_id=self.kwargs["performance_id"])


class ScheduleSeatListView(generics.ListAPIView):
    """GET /api/schedules/{id}/seats/ — 14.3절"""

    serializer_class = SeatSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Seat.objects.filter(schedule_id=self.kwargs["schedule_id"])


class SeatHoldView(APIView):
    """POST/DELETE /api/seats/{id}/hold/ — 14.3절, 5.1절, 6.4절"""

    def post(self, request, seat_id):
        seat = Seat.objects.get(pk=seat_id)
        client_ip = request.META.get("REMOTE_ADDR", "")
        services.hold_seat(request.user.member_id, seat.schedule_id, seat_id, client_ip)
        return success_response({"seat_id": seat_id, "held_for_seconds": 300})

    def delete(self, request, seat_id):
        seat = Seat.objects.get(pk=seat_id)
        services.release_seat_hold(request.user.member_id, seat.schedule_id, seat_id)
        return success_response()


class AdminPerformanceCreateView(generics.CreateAPIView):
    """POST /api/admin/performances/ — 11.1절 공연 관리"""

    queryset = Performance.objects.all()
    serializer_class = PerformanceDetailSerializer
    permission_classes = [IsAdmin]


class AdminPerformanceUpdateView(generics.UpdateAPIView):
    """PATCH /api/admin/performances/{id}/"""

    queryset = Performance.objects.all()
    serializer_class = PerformanceDetailSerializer
    lookup_url_kwarg = "performance_id"
    lookup_field = "performance_id"
    permission_classes = [IsAdmin]


class PopularPerformanceListView(generics.ListAPIView):
    """
    GET /api/performances/popular/ — 새로 추가.
    메인 페이지 '인기 공연' 카드 전용. 기존 PerformanceListView(공연 전체 목록/관리용)와는
    쓰임새가 달라서 새 엔드포인트로 분리함 — 기존 뷰·시리얼라이저는 안 건드림.

    - PUBLISHED 상태만 노출
    - 실제 예매(reservation) 건수로 인기순 정렬 + HOT/NEW 뱃지 판단
    - 공연별 '가장 빠른 예정 회차' 날짜 하나를 골라 표시용으로 내려줌
    """

    serializer_class = PopularPerformanceSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = (
            Performance.objects.filter(performance_status=PerformanceStatus.PUBLISHED)
            .annotate(reservation_count=Count("schedules__reservation"))
            .order_by("-reservation_count", "-created_at")
        )
        performances = list(qs)
        for p in performances:
            upcoming = (
                p.schedules.filter(performance_date__gte=date.today())
                .order_by("performance_date")
                .first()
            )
            p.display_date = _format_date_ko(upcoming.performance_date) if upcoming else None

            if p.reservation_count >= 50:
                p.badge = "hot"
            elif p.created_at >= timezone.now() - timezone.timedelta(days=7):
                p.badge = "new"
            else:
                p.badge = None
        return performances
