import csv
from django.core.management.base import BaseCommand
from django.utils import timezone
from app.models import RoadSegment, SpeedReading


class Command(BaseCommand):
    help = "Import road segments and speed readings from CSV"

    def add_arguments(self, parser):
        parser.add_argument("csv_file", type=str)

    def handle(self, *args, **kwargs):
        file_path = kwargs["csv_file"]

        with open(file_path, newline="") as csvfile:
            reader = csv.DictReader(csvfile)

            for row in reader:
                # Creates a new road segment
                road = RoadSegment.objects.create(
                    name=f"Road {row['ID']}",
                    long_start=float(row["Long_start"]),
                    lat_start=float(row["Lat_start"]),
                    long_end=float(row["Long_end"]),
                    lat_end=float(row["Lat_end"]),
                )

                # Creates a new speed reading
                SpeedReading.objects.create(
                    roadSegment=road,
                    avgSpeed=float(row["Speed"]),
                    dateTime=timezone.now(),
                )

                self.stdout.write("Added Road " + {row['ID'])

        self.stdout.write(self.style.SUCCESS("Import completed!"))
