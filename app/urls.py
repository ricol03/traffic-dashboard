from django.contrib import admin
from django.urls import path

from .views import (
    LoginView,
    RegisterView,
    ReadRoadSegmentView,
    CreateRoadSegmentView,
    UpdateRoadSegmentView,
    DeleteRoadSegmentView,
    ReadSpeedReadingView,
    CreateSpeedReadingView,
    UpdateSpeedReadingView,
    DeleteSpeedReadingView,
    ReadingCountPerRoadSegmentView,
    ReadSpeedReadingPerRoadSegmentView,
    RoadSegmentsByTrafficView
)

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)

urlpatterns = [
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="schema")),
    # User requests
    path("auth/login", LoginView.as_view()),
    path("auth/register", RegisterView.as_view()),
    # Road Segment requests
    path("road/", ReadRoadSegmentView.as_view()),
    path("road/create", CreateRoadSegmentView.as_view()),
    path("road/<int:id>/update", UpdateRoadSegmentView.as_view()),
    path("road/<int:id>/delete", DeleteRoadSegmentView.as_view()),
    path("road/<int:id>/readings", ReadingCountPerRoadSegmentView.as_view()),
    path("road/intensity", RoadSegmentsByTrafficView.as_view()),

    # Speed Reading requests
    path("readings/all", ReadSpeedReadingView.as_view()),
    path("readings/road/<int:id>", ReadSpeedReadingPerRoadSegmentView.as_view()),
    path("readings/create", CreateSpeedReadingView.as_view()),
    path("readings/<int:id>/update", UpdateSpeedReadingView.as_view()),
    path("readings/<int:id>/delete", DeleteSpeedReadingView.as_view()),
]
