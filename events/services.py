"""
참조: 개발 기능 명세서 v2.0 9장(사회공헌 이벤트), 10장 흐름
"""
import uuid

from django.db import transaction

from .models import CollectibleStatus, DigitalCollectible, Event, EventReward, EventRewardType


def is_reservation_eligible(event: Event, reservation) -> bool:
    """9.3절: 결제 성공한 예매가 이벤트 대상 공연인지 확인한다."""
    return reservation.schedule.performance_id == event.performance_id


@transaction.atomic
def grant_event_reward(member, event: Event, reservation=None) -> EventReward:
    """
    9.3절 흐름: event_reward 생성 -> DONATION_POINT 적립 -> Digital Collectible 지급.
    중복 지급은 event_reward의 UNIQUE(event_id, member_id, reward_type) 제약으로 방지된다(3.1-11절).
    TODO(18장): 실제 적립 포인트 계산 로직, 컬렉터블 발급 조건은 팀 확정 필요.
    """
    reward, _ = EventReward.objects.get_or_create(
        event=event,
        member=member,
        reward_type=EventRewardType.DONATION_POINT,
        defaults={"reward_value": 0},
    )

    DigitalCollectible.objects.get_or_create(
        member=member,
        performance_id=event.performance_id,
        source_event=event,
        source_reservation=reservation,
        defaults={
            "collectible_name": f"{event.event_name} Supporter Badge",
            "collectible_code": f"DC-{uuid.uuid4().hex[:10].upper()}",
            "collectible_status": CollectibleStatus.ISSUED,
        },
    )
    return reward
