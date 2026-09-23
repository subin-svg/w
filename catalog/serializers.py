from rest_framework import serializers

from .models import Performance, PerformanceSchedule, Seat


class PerformanceListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Performance
        fields = ["performance_id", "performance_name", "venue_name", "base_price", "genre", "performance_status"]


class PerformanceDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Performance
        fields = "__all__"


class PerformanceScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = PerformanceSchedule
        fields = [
            "schedule_id", "performance", "performance_date", "start_time", "end_time",
            "sale_status", "sale_start_at", "sale_end_at",
        ]


class SeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seat
        fields = ["seat_id", "schedule", "seat_number", "seat_grade", "seat_price", "seat_status"]


class PopularPerformanceSerializer(serializers.ModelSerializer):
    """
    새로 추가 — 메인 페이지 '인기 공연' 카드 전용.
    WEB 프론트가 기대하는 필드명(id/title/category/venue/date/badge) 그대로 내려줌.
    get_genre_display()로 한글 라벨로 변환, 날짜/뱃지는 view에서 annotate/계산해서 채워줌.
    """
    id = serializers.IntegerField(source="performance_id")
    title = serializers.CharField(source="performance_name")
    category = serializers.CharField(source="get_genre_display")
    venue = serializers.CharField(source="venue_name")
    date = serializers.SerializerMethodField()
    badge = serializers.SerializerMethodField()

    class Meta:
        model = Performance
        fields = ["id", "title", "category", "venue", "date", "badge"]

    def get_date(self, obj):
        return getattr(obj, "display_date", None)

    def get_badge(self, obj):
        return getattr(obj, "badge", None)
