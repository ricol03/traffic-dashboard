import pytest
from rest_framework import status


@pytest.mark.django_db
def test_register(api_client):
    response = api_client.post(
        "/api/auth/register", {"username": "newuser", "password": "123456"}
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data
    assert "refresh" in response.data


@pytest.mark.django_db
def test_login(api_client, user):
    response = api_client.post(
        "/api/auth/login", {"username": "user", "password": "password"}
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data


@pytest.mark.django_db
def test_invalid_login(api_client, user):
    response = api_client.post(
        "/api/auth/login", {"username": "user", "password": "wrong"}
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
