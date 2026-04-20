import pytest
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken

from app.models import RoadSegment


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(username="user", password="password")


@pytest.fixture
def admin(db):
    return User.objects.create_superuser(username="admin", password="password")


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }


@pytest.fixture
def user_token(user):
    return get_tokens_for_user(user)


@pytest.fixture
def admin_token(admin):
    return get_tokens_for_user(admin)


@pytest.fixture
def auth_user(api_client, user_token):
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {user_token['access']}")
    return api_client


@pytest.fixture
def auth_admin(api_client, admin_token):
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {admin_token['access']}")
    return api_client


@pytest.fixture
def road(db):
    return RoadSegment.objects.create(
        name="Main Road",
        long_start=100.01,
        long_end=101.02,
        lat_start=102.03,
        lat_end=103.04,
    )
