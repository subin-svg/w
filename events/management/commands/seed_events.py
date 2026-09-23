"""
프론트엔드(event_list.html / event_detail.html) 더미데이터와 1:1로 매칭되는
테스트용 event 데이터를 DB에 심는 관리 명령어.
 
실행: python manage.py seed_events
"""
from datetime import datetime
 
from django.core.management.base import BaseCommand
 
from catalog.models import Performance
from events.models import Event, EventCategory, EventStatus
 
 
class Command(BaseCommand):
    help = "이벤트 페이지 테스트용 더미 Performance 1건 + Event 6건을 DB에 생성합니다."
 
    def handle(self, *args, **options):
        performance, created = Performance.objects.get_or_create(
            performance_name="LINKTICKET 테스트 공연",
            defaults={},
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f"테스트 공연 생성됨: {performance}"))
        else:
            self.stdout.write(f"기존 테스트 공연 사용: {performance}")
 
        events_data = [
            {
                "event_name": "EARLY BIRD 할인 이벤트",
                "event_type": EventCategory.PREORDER,
                "event_start": datetime(2025, 4, 1),
                "event_end": datetime(2025, 4, 30),
            },
            {
                "event_name": "LINK TICKET 멤버십 특별 혜택",
                "event_type": EventCategory.MEMBERSHIP,
                "event_start": datetime(2025, 4, 1),
                "event_end": datetime(2025, 12, 31),
            },
            {
                "event_name": "공연 인증샷 이벤트",
                "event_type": EventCategory.SNS,
                "event_start": datetime(2025, 4, 5),
                "event_end": datetime(2025, 5, 10),
            },
            {
                "event_name": "친구와 함께 예매하면 할인!",
                "event_type": EventCategory.PROMO,
                "event_start": datetime(2025, 4, 10),
                "event_end": datetime(2025, 5, 15),
            },
            {
                "event_name": "아티스트 사인회 초대 이벤트",
                "event_type": EventCategory.FAN,
                "event_start": datetime(2025, 4, 15),
                "event_end": datetime(2025, 5, 20),
            },
            {
                "event_name": "제휴사 할인 혜택",
                "event_type": EventCategory.PARTNER,
                "event_start": datetime(2025, 4, 1),
                "event_end": datetime(2025, 6, 30),
            },
        ]
 
        for data in events_data:
            event, created = Event.objects.get_or_create(
                event_name=data["event_name"],
                defaults={
                    "performance": performance,
                    "event_type": data["event_type"],
                    "event_start": data["event_start"],
                    "event_end": data["event_end"],
                    "event_status": EventStatus.ACTIVE,
                },
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"이벤트 생성됨: {event.event_name}"))
            else:
                self.stdout.write(f"이미 존재하는 이벤트: {event.event_name}")
 
        self.stdout.write(self.style.SUCCESS("시드 작업 완료!"))