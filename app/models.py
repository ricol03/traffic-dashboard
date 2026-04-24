from django.db import models
from django.utils import timezone
import datetime

class RoadSegment(models.Model):
    """
    Represents a defined segment of road geometry connecting two points.

    This model stores the name of the segment along with the starting
    and ending coordinates (longitude/latitude) to define its spatial extent.
    """
    name = models.CharField(max_length=255)

    # Starting coordinates
    long_start = models.FloatField()
    lat_start = models.FloatField()

    # Ending coordinates
    long_end = models.FloatField()
    lat_end = models.FloatField()

    def __str__(self):
        """
        Returns a human-readable string representation of the road segment name.
        """
        return self.name


class SpeedReading(models.Model):
    """
    Represents a defined reading of speed in a given road segment.

    This model stores the ID of the road segment, along with the datetime,
    average speed and calculated intensity.
    """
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
        """
        Whenever the speed reading is saved, the intensity is calculated
        through the define_intensity function.
        """
        self.trafficIntensity = self.define_intensity()
        super().save(*args, **kwargs)

    def __str__(self):
        """
        Returns a human-readable string representation of the speed reading,
        consisting of the road segment name and the reading's datetime.
        """
        return self.road_segment.name + " at " + str(self.dateTime)
