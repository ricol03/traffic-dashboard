from django.db import models
from django.utils import timezone
import datetime


class RoadSegment(models.Model):
    name = models.CharField(max_length=255)
    long_start = models.FloatField()
    lat_start = models.FloatField()
    long_end = models.FloatField()
    lat_end = models.FloatField()

    def __str__(self):
        return self.name


class SpeedReading(models.Model):
    def define_intensity(self):
        if self.avgSpeed <= 20:
            return "High"
        elif self.avgSpeed > 20 and self.avgSpeed <= 50:
            return "Medium"
        else:
            return "Low"

    roadSegment = models.ForeignKey(
        RoadSegment, on_delete=models.CASCADE, related_name="speed_readings"
    )

    avgSpeed = models.FloatField()
    trafficIntensity = models.CharField(editable=False)
    dateTime = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        self.trafficIntensity = self.define_intensity()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.road_segment.name + " at " + str(self.dateTime)
