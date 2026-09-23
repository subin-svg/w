"""
?꾨줈?앺듃 猷⑦듃 URL. 媛??깆쓽 urls.py瑜?/api/ ?섏쐞濡?include?쒕떎.
李몄“: 媛쒕컻 湲곕뒫 紐낆꽭??v2.0 13.3??API 紐⑸줉 (紐⑤뱺 API 寃쎈줈??/api/ ?꾨━?쎌뒪瑜?媛뽯뒗??
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("payment/", include("payments.ui_urls")),
    # Django 湲곕낯 愿由ъ옄 ?ъ씠?? 紐낆꽭?쒖쓽 /api/admin/* (?댁쁺 愿由?API)? 寃쎈줈媛
    # 寃뱀튂吏 ?딅룄濡?/admin-site/濡?遺꾨━?덈떎.
    path("admin-site/", admin.site.urls),
    path("api/", include("accounts.urls")),
    path("api/", include("catalog.urls")),
    path("api/", include("reservations.urls")),
    path("api/", include("payments.urls")),
    path("api/", include("tickets.urls")),
    path("api/", include("coupons.urls")),
    path("api/", include("events.urls")),
    path("api/", include("notices.urls")),
    path("api/", include("dashboard.urls")),
]
