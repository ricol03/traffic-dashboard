import csv
from django.core.management.base import BaseCommand
from django.utils import timezone
from app.models import RoadSegment, SpeedReading


class Command(BaseCommand):
    """
    Manages the process of importing historical road data into the database.

    This command reads a specified CSV file containing records for road segments
    and associated speed readings. It processes each row sequentially to create
    a corresponding RoadSegment object and a related SpeedReading object in the system.
    """
    help = "Import road segments and speed readings from CSV"

    def add_arguments(self, parser):
        """
        Registers the required command-line arguments for the importer command.

        This method tells Django's command runner that exactly one positional
        argument is expected: the full path to the source CSV file.

        Args:
            parser (argparse.ArgumentParser): The argument parser object provided by
                the framework, used to register CLI arguments.
        """
        parser.add_argument("csv_file", type=str)

    def handle(self, *args, **kwargs):
        """
        Reads and processes the data from the specified CSV file path.

        The function takes the file path provided by the command line arguments
        and iterates through the records:

        1. Creates a parent RoadSegment record for each unique ID found in the CSV.
        2. For that segment, creates one or more related SpeedReading records.

        Args:
            args (typing.Tuple): Variable positional arguments. These are typically empty
                                  or unused in this context but must be accepted by
                                  the method signature.
            kwargs (dict): A dictionary containing keyword arguments passed from the
                            command line, most importantly 'csv_file' (the file path).

        Raises:
            FileNotFoundError: If the provided file_path does not exist or is inaccessible.

        Returns:
            None: Writes status messages directly to standard output using self.stdout.
        """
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

                self.stdout.write("Added Road " + {row['ID']})

        self.stdout.write(self.style.SUCCESS("Import completed!"))
