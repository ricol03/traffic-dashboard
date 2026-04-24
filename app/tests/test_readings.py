import pytest
from rest_framework import status
from app.models import SpeedReading

"""
This function tests the speed reading creation functionality.
It asserts a successful creation, aswell as a HTTP 200 code.
"""
@pytest.mark.django_db
def test_create_reading(auth_admin, road):
    response = auth_admin.post(
        "/api/readings/create", {"roadSegment": road.id, "avgSpeed": 50}, format="json"
    )

    assert response.status_code == status.HTTP_200_OK
    assert SpeedReading.objects.exists()


"""
This function tests the speed reading creation functionality, in an invalid state.
It asserts a HTTP 404 code.
"""
@pytest.mark.django_db
def test_create_invalid_road(auth_admin):
    response = auth_admin.post(
        "/api/readings/create", {"roadSegment": 999, "avgSpeed": 50}, format="json"
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


"""
This function tests the speed reading count per road segment functionality.
It asserts a length of 1, aswell as a HTTP 200 code.
"""
@pytest.mark.django_db
def test_reading_count_per_road(api_client, road):
    SpeedReading.objects.create(roadSegment=road, avgSpeed=60)

    response = api_client.get(f"/api/road/{road.id}/readings")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1


"""
This function tests the speed reading count per road segment functionality, with no elements.
It asserts a HTTP 404 code.
"""
@pytest.mark.django_db
def test_no_reading_count(api_client, road):
    response = api_client.get(f"/api/road/{road.id}/readings")

    assert response.status_code == status.HTTP_404_NOT_FOUND


"""
This function tests the speed reading updating functionality.
It asserts an updated value of avgSpeed (80) and a HTTP 200 code.
"""
@pytest.mark.django_db
def test_update_reading(auth_admin, road):
    reading = SpeedReading.objects.create(roadSegment=road, avgSpeed=40)

    response = auth_admin.patch(f"/api/readings/{reading.id}/update", {"avgSpeed": 80})

    assert response.status_code == status.HTTP_200_OK
    assert response.data["avgSpeed"] == 80


"""
This function tests the speed reading deletion functionality.
It asserts a HTTP 204 code.
"""
@pytest.mark.django_db
def test_delete_reading(auth_admin, road):
    reading = SpeedReading.objects.create(roadSegment=road, avgSpeed=40)

    response = auth_admin.delete(f"/api/readings/{reading.id}/delete")

    assert response.status_code == status.HTTP_204_NO_CONTENT
