import pytest
from rest_framework import status
from app.models import SpeedReading


@pytest.mark.django_db
def test_create_reading(auth_admin, road):
    response = auth_admin.post(
        "/api/readings/create", {"roadSegment": road.id, "avgSpeed": 50}, format="json"
    )

    assert response.status_code == status.HTTP_200_OK
    assert SpeedReading.objects.exists()


@pytest.mark.django_db
def test_create_invalid_road(auth_admin):
    response = auth_admin.post(
        "/api/readings/create", {"roadSegment": 999, "avgSpeed": 50}, format="json"
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_reading_count_per_road(api_client, road):
    SpeedReading.objects.create(roadSegment=road, avgSpeed=60)

    response = api_client.get(f"/api/road/{road.id}/readings")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1


@pytest.mark.django_db
def test_no_reading_count(api_client, road):
    response = api_client.get(f"/api/road/{road.id}/readings")

    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_update_reading(auth_admin, road):
    reading = SpeedReading.objects.create(roadSegment=road, avgSpeed=40)

    response = auth_admin.patch(f"/api/readings/{reading.id}/update", {"avgSpeed": 80})

    assert response.status_code == status.HTTP_200_OK
    assert response.data["avgSpeed"] == 80


@pytest.mark.django_db
def test_delete_reading(auth_admin, road):
    reading = SpeedReading.objects.create(roadSegment=road, avgSpeed=40)

    response = auth_admin.delete(f"/api/readings/{reading.id}/delete")

    assert response.status_code == status.HTTP_204_NO_CONTENT
