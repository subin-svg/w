"""
참조: 14.5절(예매완료 화면 이벤트 참여 결과), 14.9절(관리자 이벤트 관리)
"""
from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
 
from common.mixins import EnvelopeMixin
from common.permissions import IsAdmin
from common.response import success_response
from reservations.models import Reservation
 
from . import services
from .models import Event
from .serializers import EventSerializer, NFT_CATALOG, NftCatalogSerializer
 
 
class EventListView(EnvelopeMixin, generics.ListAPIView):
    """GET /api/events/?event_type=PREORDER"""
 
    serializer_class = EventSerializer
 
    def get_queryset(self):
        qs = Event.objects.all().order_by("-event_start")
        event_type = self.request.query_params.get("event_type")
        if event_type:
            qs = qs.filter(event_type=event_type)
        return qs
 
 
class EventDetailView(generics.RetrieveAPIView):
    """GET /api/events/{event_id}/"""
 
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    lookup_url_kwarg = "event_id"
    lookup_field = "pk"
 
 
class EventParticipateView(APIView):
    """POST /api/events/{id}/participate/"""
 
    def post(self, request, event_id):
        event = Event.objects.get(pk=event_id)
        reservation_id = request.data.get("reservation_id")
        reservation = Reservation.objects.get(pk=reservation_id) if reservation_id else None
 
        if reservation and not services.is_reservation_eligible(event, reservation):
            return success_response({"eligible": False})
 
        reward = services.grant_event_reward(request.user, event, reservation)
        return success_response({"eligible": True, "reward_id": reward.reward_id})
 
 
class AdminEventCreateView(EnvelopeMixin, generics.CreateAPIView):
    """POST /api/admin/events/ — 10.7절/11.1절"""
 
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsAdmin]
 
 
class NftListView(APIView):
    """GET /api/nft/  -> NFT 컬렉션(구매 가능한 상품) 목록"""
 
    def get(self, request):
        items = NFT_CATALOG
        category = request.query_params.get("category")
        artist = request.query_params.get("artist")
        if category:
            items = [n for n in items if n["category"] == category]
        if artist:
            items = [n for n in items if n["artist"] == artist]
 
        serializer = NftCatalogSerializer(items, many=True)
        return success_response(serializer.data)
 
 
class NftDetailView(APIView):
    """GET /api/nft/{nft_id}/ -> NFT 컬렉션 상세 (nft_payment.html에서 사용)"""
 
    def get(self, request, nft_id):
        item = next((n for n in NFT_CATALOG if n["nft_id"] == nft_id), None)
        if item is None:
            return Response({"detail": "해당 NFT를 찾을 수 없습니다."}, status=404)
 
        serializer = NftCatalogSerializer(item)
        return success_response(serializer.data)