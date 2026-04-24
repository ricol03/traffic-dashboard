import pytest
from rest_framework import status

"""
This function tests the register functionality.
It asserts an access and refresh token, aswell as a HTTP 200 code.
"""
@pytest.mark.django_db
def test_register(api_client):
    response = api_client.post(
        "/api/auth/register", {"username": "newuser", "password": "123456"}
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data
    assert "refresh" in response.data

"""
This function tests the login functionality.
It asserts an access token, aswell as a HTTP 200 code.
"""
@pytest.mark.django_db
def test_login(api_client, user):
    response = api_client.post(
        "/api/auth/login", {"username": "user", "password": "password"}
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data

"""
This function tests the login functionality, in an invalid state.
It asserts a HTTP 400 code.
"""
@pytest.mark.django_db
def test_invalid_login(api_client, user):
    response = api_client.post(
        "/api/auth/login", {"username": "user", "password": "wrong"}
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
