from rest_framework import serializers

from .models import DigitalCollectible, Event, EventReward

# 이벤트 카테고리별 고정 설명 문구 (데모 프로젝트라 이벤트별 개별 입력 대신 카테고리 기준으로 고정)
EVENT_TYPE_DESCRIPTIONS = {
    "PREORDER": "지금, 가장 특별한 가격으로 공연을 만나보세요! 기간 내 예매 시 다양한 할인 혜택을 드립니다.",
    "MEMBERSHIP": "멤버십 회원만을 위한 다양한 혜택과 선예매 기회를 드립니다.",
    "PROMO": "함께할수록 더 즐거운 공연, 지금 확인해보세요!",
    "SNS": "공연장의 뜨거운 순간을 공유하고 푸짐한 선물을 받아보세요!",
    "FAN": "공연 티켓 예매하고 아티스트와 가까워질 특별한 기회!",
    "PARTNER": "다양한 제휴사와 함께하는 특별한 할인 혜택을 만나보세요!",
}


class EventSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "event_id", "performance", "event_name", "event_type",
            "event_start", "event_end", "event_status", "image_url", "description",
        ]

    def get_image_url(self, obj):
        return f"/nfs-storage/events/{obj.event_id}.jpg"

    def get_description(self, obj):
        return EVENT_TYPE_DESCRIPTIONS.get(obj.event_type, "")


class EventRewardSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventReward
        fields = ["reward_id", "event", "member", "reward_type", "reward_value", "reward_detail", "issued_at"]


class DigitalCollectibleSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = DigitalCollectible
        fields = [
            "collectible_id", "collectible_name", "collectible_code",
            "collectible_status", "issued_at", "image_url",
        ]

    def get_image_url(self, obj):
        return f"/nfs-storage/nft/{obj.collectible_id}.jpg"
 
# NFT 컬렉션(구매 가능한 상품) 고정 데이터
# 가격/카테고리/한정수량/소유자수는 DB 어디에도 없는 값 -> 데모 프로젝트라 새 컬렉션을
# 계속 추가하지 않으므로 event 설명 문구처럼 코드에 고정으로 박아둠.
# 실제 구매(결제) 완료 후 회원에게 발급되는 기록만 DigitalCollectible 테이블에 남는다.
NFT_CATALOG = [
    {"nft_id": 1, "artist": "IU", "nft_name": "THE WINNING NFT", "category": "콘서트",
     "price": 150000, "quantity": 1000, "owners": 342, "badge": "NEW"},
    {"nft_id": 2, "artist": "SEVENTEEN", "nft_name": "RIGHT HERE WORLD TOUR", "category": "콘서트",
     "price": 120000, "quantity": 2000, "owners": 892, "badge": "NEW"},
    {"nft_id": 3, "artist": "aespa", "nft_name": "SYNK : PARALLEL LINE", "category": "콘서트",
     "price": 130000, "quantity": 1500, "owners": 721, "badge": "HOT"},
    {"nft_id": 4, "artist": "임영웅", "nft_name": "IM HERO TOUR 2025", "category": "콘서트",
     "price": 200000, "quantity": 1000, "owners": 612, "badge": "LIMITED"},
    {"nft_id": 5, "artist": "뮤지컬 위키드", "nft_name": "ORIGINAL NFT", "category": "뮤지컬",
     "price": 180000, "quantity": 800, "owners": 301, "badge": "NEW"},
    {"nft_id": 6, "artist": "서울 뮤직 페스티벌", "nft_name": "SEOUL 2025", "category": "페스티벌",
     "price": 90000, "quantity": 2500, "owners": 1024, "badge": "HOT"},
    {"nft_id": 7, "artist": "NCT DREAM", "nft_name": "THE DREAM SHOW 3", "category": "콘서트",
     "price": 110000, "quantity": 1500, "owners": 658, "badge": "LIMITED"},
    {"nft_id": 8, "artist": "스페셜 컬렉션", "nft_name": "COMING SOON", "category": "기타",
     "price": None, "quantity": None, "owners": None, "badge": "NEW"},
]
 
 
class NftCatalogSerializer(serializers.Serializer):
    """DB 테이블이 아니라 NFT_CATALOG 고정 리스트를 직렬화하는 용도"""
    nft_id = serializers.IntegerField()
    artist = serializers.CharField()
    nft_name = serializers.CharField()
    category = serializers.CharField()
    price = serializers.IntegerField(allow_null=True)
    quantity = serializers.IntegerField(allow_null=True)
    owners = serializers.IntegerField(allow_null=True)
    badge = serializers.CharField()
    image_url = serializers.SerializerMethodField()
 
    def get_image_url(self, obj):
        return f"/nfs-storage/nft/{obj['nft_id']}.jpg"