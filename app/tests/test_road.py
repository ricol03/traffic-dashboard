import pytest
from rest_framework import status
from app.models import RoadSegment


"""
This function tests the road segment listing functionality.
It asserts a HTTP 200 code.
"""
@pytest.mark.django_db
def test_list_roads(api_client, road):
    response = api_client.get("/api/road/")
    assert response.status_code == status.HTTP_200_OK


"""
This function tests the road segment creation functionality, without authorization.
It asserts a HTTP 401 code.
"""
@pytest.mark.django_db
def test_create_requires_auth(api_client):
    response = api_client.post(
        "/api/road/create",
        {
            "name": "A1",
            "lat_start": 33.01,
            "lat_end": 33.02,
            "long_start": 66.01,
            "long_end": 66.02,
        },
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


"""
This function tests the road segment creation functionality.
It asserts a newly added road segment, and a HTTP 200 code.
"""
@pytest.mark.django_db
def test_create_authenticated(auth_admin):
    response = auth_admin.post(
        "/api/road/create",
        {
            "name": "A1",
            "lat_start": 33.01,
            "lat_end": 33.02,
            "long_start": 66.01,
            "long_end": 66.02,
        },
    )

    assert response.status_code == status.HTTP_200_OK
    assert RoadSegment.objects.filter(name="A1").exists()


"""
This function tests the road segment deletion functionality, without authorization.
It asserts a HTTP 403 code.
"""
@pytest.mark.django_db
def test_delete_requires_admin(auth_user, road):
    response = auth_user.delete(f"/api/road/{road.id}/delete")
    assert response.status_code == status.HTTP_403_FORBIDDEN


"""
This function tests the road segment deletion functionality.
It asserts a HTTP 204 code.
"""
@pytest.mark.django_db
def test_admin_can_delete(auth_admin, road):
    response = auth_admin.delete(f"/api/road/{road.id}/delete")
    assert response.status_code == status.HTTP_204_NO_CONTENT


"""
This function tests the road segment updating functionality.
It asserts an updated road segment, and a HTTP 200 code.
"""
@pytest.mark.django_db
def test_update_road(auth_admin, road):
    response = auth_admin.patch(
        f"/api/road/{road.id}/update", {"name": "Updated"}, format="json"
    )

    assert response.status_code == 200
    assert response.data["name"] == "Updated"
