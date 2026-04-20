from rest_framework import serializers
from .models import RoadSegment, SpeedReading

# Model serializers

class RoadSegmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoadSegment
        fields = "__all__"


class SpeedReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpeedReading
        fields = "__all__"


# Swagger serializers; used for simplifying
# error, message, etc. response structure


class UserAuthSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()


class TokenSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()


class ErrorSerializer(serializers.Serializer):
    error = serializers.CharField()


class MessageSerializer(serializers.Serializer):
    message = serializers.CharField()


class CountSerializer(serializers.Serializer):
    count = serializers.IntegerField()


class CreateOrUpdateRoadSegmentSerializer:
    name = (serializers.CharField(),)
    latStart = (serializers.FloatField(),)
    latEnd = (serializers.FloatField(),)
    longStart = (serializers.FloatField(),)
    longEnd = serializers.FloatField()


class ResultRoadSegmentSerializer:
    id = (serializers.IntegerField(),)
    name = (serializers.CharField(),)
    latStart = (serializers.FloatField(),)
    latEnd = (serializers.FloatField(),)
    longStart = (serializers.FloatField(),)
    longEnd = serializers.FloatField()


class ResultSpeedReadingSerializer:
    id = (serializers.IntegerField(),)
    avgSpeed = (serializers.FloatField(),)
    trafficIntensity = (serializers.CharField(),)
    dateTime = (serializers.DateTimeField(),)
    roadSegment = serializers.IntegerField()


class CreateOrUpdateSpeedReadingSerializer:
    avgSpeed = serializers.FloatField()
    roadSegment = serializers.IntegerField()
