from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAdminUser
from rest_framework import serializers
from django.contrib.auth.models import User
from django.db.models import OuterRef, Subquery

from drf_spectacular.utils import (
    extend_schema,
    OpenApiParameter,
    OpenApiExample,
    inline_serializer,
)
from drf_spectacular.types import OpenApiTypes

from .models import RoadSegment, SpeedReading

from .serializers import (
    RoadSegmentSerializer,
    SpeedReadingSerializer,
    UserAuthSerializer,
    TokenSerializer,
    ErrorSerializer,
    MessageSerializer,
    CountSerializer,
    ResultRoadSegmentSerializer,
    CreateOrUpdateRoadSegmentSerializer,
    ResultSpeedReadingSerializer,
    CreateOrUpdateSpeedReadingSerializer,
)


@extend_schema(
    summary="Logs an user in",
    description="One logs in with an username and password; \
    if successful, the user receives a token.",
    request=UserAuthSerializer,
    responses={200: TokenSerializer, 400: ErrorSerializer},
    examples=[
        OpenApiExample(
            "Missing credentials",
            value={"error": "The username and/or password are missing"},
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "Invalid credentials",
            value={"error": "Authentication failed"},
            response_only=True,
            status_codes=["400"],
        ),
    ],
)
class LoginView(APIView):
    """
    Handles user authentication by accepting a username and password.

    This view interacts with Django's authentication backend to verify credentials.
    Upon success, it generates and returns both an access token and a refresh token.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        """
        Authenticates the user based on provided credentials.

        Expects JSON data containing 'username' and 'password'.

        Args:
            request (rest_framework.request.Request): The incoming HTTP request object.
            Must contain 'username' and 'password' in the data payload.

        Returns:
            Response: A successful response containing token strings (HTTP 200)
                      if authentication succeeds, or an error response (HTTP 400)
                      otherwise.
        """
        username = request.data.get("username")
        password = request.data.get("password")

        # Input validation
        if not username or not password:
            return Response(
                {"error": "The username and/or password are missing"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Authentication attempt
        user = authenticate(username=username, password=password)

        if user:
            refresh = RefreshToken.for_user(user)

            return Response(
                {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                }
            )

        return Response(
            {"error": "Authentication failed"},
            status=status.HTTP_400_BAD_REQUEST,
        )


@extend_schema(
    summary="Registers a new user ",
    description="One creates a new account with an unique username and password; \
    if successful, the user gets automatically logged in and receives a token.",
    request=UserAuthSerializer,
    responses={200: TokenSerializer, 400: ErrorSerializer},
    examples=[
        OpenApiExample(
            "Missing credentials",
            value={"error": "The username and/or password are missing"},
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "Existing user",
            value={"error": "User already exists"},
            response_only=True,
            status_codes=["400"],
        ),
    ],
)
class RegisterView(APIView):
    """
    Handles user registration by accepting a username and password.

    This view interacts with both Django's object creation and authentication backend
    to create the new user and verify credentials.
    Upon success, it generates and returns both an access token and a refresh token.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        """
        Creates and authenticates the user based on provided credentials.

        Expects JSON data containing 'username' and 'password'.

        Args:
            request (rest_framework.request.Request): The incoming HTTP request object.
            Must contain 'username' and 'password' in the data payload.

        Returns:
            Response: A successful response containing token strings (HTTP 200)
                      if creations and authentication succeeds, or an error
                      response (HTTP 400) instead.
        """

        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response(
                {"error": "The username and/or password are missing"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {"error": "User already exists"}, status=status.HTTP_400_BAD_REQUEST
            )

        # Creates user object and inserts it in the DB
        User.objects.create_user(username=username, password=password)

        # Authentication attempt
        user = authenticate(username=username, password=password)

        if user:
            refresh = RefreshToken.for_user(user)

            return Response(
                {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh),
                }
            )

        return Response(
            {"error": "Authentication failed after user creation"},
            status=status.HTTP_400_BAD_REQUEST,
        )


@extend_schema(
    summary="Reads road segments",
    description="The user can see all road segments available.",
    responses={200: ResultRoadSegmentSerializer},
)
class ReadRoadSegmentView(generics.ListCreateAPIView):
    """
    Handles road segment reading.

    This view interacts with Django's objects and shows every road segment present
    on the database.
    Upon success, it returns a JSON list with all road segments.
    """
    permission_classes = [AllowAny]

    queryset = RoadSegment.objects.all()
    serializer_class = RoadSegmentSerializer


@extend_schema(
    summary="Creates road segments",
    description="(Requires Admin Privileges) The user can create a new road segment.",
    auth=[{"BearerAuth": []}],
    request=CreateOrUpdateRoadSegmentSerializer,
    responses={200: MessageSerializer, 400: ErrorSerializer},
    examples=[
        OpenApiExample(
            "Success creating road segment",
            value={"message": "Road segment added successfully"},
            response_only=True,
            status_codes=["200"],
        ),
        OpenApiExample(
            "Name missing",
            value={"error": "Name doesn't exist"},
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "Invalid latitude(s)/longitude(s)",
            value={
                "error": "Please make sure all longitude and/or latitude values are valid"
            },
            response_only=True,
            status_codes=["400"],
        ),
    ],
)
class CreateRoadSegmentView(generics.ListCreateAPIView):
    """
    Handles road segment creation by accepting a request containing road segment information.
    Requires admin privileges.

    This view interacts with Django's object creation backend
    and creates a new road segment with said information.
    Upon success, it either returns a success message or an error message.
    """
    permission_classes = [IsAdminUser]

    def post(self, request):
        """
        Creates the road segment based on provided information.

        Expects JSON data containing 'name', 'longStart, 'longEnd', 'latStart', 'latEnd'.

        Args:
            request (rest_framework.request.Request): The incoming HTTP request object.
            Must contain 'name', 'longStart, 'longEnd', 'latStart', 'latEnd' in the data payload.

        Returns:
            Response: A response containing a success message (HTTP 200)
                      if creation fails, or any other error arises, it throws an error
                      response (HTTP 400) instead.
        """
        name = request.data.get("name")
        longStart = request.data.get("long_start")
        longEnd = request.data.get("long_end")
        latStart = request.data.get("lat_start")
        latEnd = request.data.get("lat_end")

        # Validation attempt
        if not name:
            return Response(
                {"error": "Name doesn't exist"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        elif not longStart or not longEnd or not latStart or not latEnd:
            return Response(
                {
                    "error": "Please make sure all longitude and/or latitude values are valid"
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        else:
            RoadSegment.objects.create(
                name=name,
                long_start=longStart,
                long_end=longEnd,
                lat_start=latStart,
                lat_end=latEnd,
            )

            return Response(
                {"message": "Road segment added successfully"},
                status=status.HTTP_200_OK,
            )


@extend_schema(
    summary="Updates road segments",
    description="(Requires Admin Privileges) The user can update an existing road segment.",
    auth=[{"BearerAuth": []}],
    request=CreateOrUpdateRoadSegmentSerializer,
    parameters=[
        OpenApiParameter(
            name="id",
            type=OpenApiTypes.INT,
            location=OpenApiParameter.PATH,
            description="ID of the road segment to update",
        )
    ],
    responses={200: MessageSerializer, 404: ErrorSerializer},
)
class UpdateRoadSegmentView(generics.UpdateAPIView):
    """
    Handles road segment updating.
    Requires admin privileges.

    This view interacts with Django's object updating backend
    and updates an existing road segment based on said information.
    Upon success, it displays the updated road segment.
    """
    permission_classes = [IsAdminUser]

    queryset = RoadSegment.objects.all()
    serializer_class = RoadSegmentSerializer
    lookup_field = "id"


@extend_schema(
    summary="Deletes road segments",
    description="(Requires Admin Privileges) The user can delete an existing road segment.",
    auth=[{"BearerAuth": []}],
    request=None,
    parameters=[
        OpenApiParameter(
            name="id",
            type=OpenApiTypes.INT,
            location=OpenApiParameter.PATH,
            description="ID of the road segment to delete",
        )
    ],
    responses={200: CreateOrUpdateRoadSegmentSerializer, 404: ErrorSerializer},
)
class DeleteRoadSegmentView(generics.DestroyAPIView):
    """
    Handles road segment deletion.
    Requires admin privileges.

    This view interacts with Django's object deletion backend
    and deletes an existing road segment based on said information.
    Upon success, it displays a success code.
    """
    permission_classes = [IsAdminUser]

    queryset = RoadSegment.objects.all()
    lookup_field = "id"


@extend_schema(
    summary="Reads speed readings",
    description="The user can read existing speed readings.",
    responses={200: ResultSpeedReadingSerializer},
)
class ReadSpeedReadingView(generics.ListCreateAPIView):
    """
    Handles reading speed readings.

    This view interacts with Django's objects and shows every speed reading present
    on the database.
    Upon success, it displays a JSON list containing every available speed reading.
    """
    queryset = SpeedReading.objects.all()
    serializer_class = SpeedReadingSerializer


@extend_schema(
    summary="Reads speed readings per road segment",
    description="The user can read speed readings, per road segments.",
    responses={200: ResultSpeedReadingSerializer, 404: ErrorSerializer},
    examples=[
        OpenApiExample(
            "No speed readings",
            value={"message": "This road segment doesn't have any speed readings"},
            response_only=True,
            status_codes=["200"],
        ),
        OpenApiExample(
            "Invalid road segment ID",
            value={"error": "Road segment not found"},
            response_only=True,
            status_codes=["404"],
        ),
    ],
)
class ReadSpeedReadingPerRoadSegmentView(generics.ListCreateAPIView):
    """
    Handles displaying speed readings per road segment.

    This view interacts with Django's objects and shows every speed reading present
    on the database, considering the chosen road segment.
    Upon success, it displays a JSON list containing every available speed reading
    adhering to that condition.
    """
    serializer_class = SpeedReadingSerializer

    def get(self, request, *args, **kwargs):
        """
        Reads the speed readings considering the selected road segment.

        Expects a query parameter containing 'id'.

        Args:
           **kwargs (dict): Dictionary of keyword arguments automatically passed
             by the URL routing system (e.g., 'id', 'pk'). The road segment ID is accessed via self.kwargs["id"].
        Returns:
            Response: A response containing either a success message or
                      a list of speed readings (HTTP 200),
                      if creation fails, or any other error arises, it throws an error
                      response (HTTP 404) instead.
        """
        road_id = self.kwargs["id"]
        queryset = SpeedReading.objects.filter(roadSegment_id=road_id)

        # Road segment verification
        if not RoadSegment.objects.filter(id=road_id).exists():
            return Response(
                {"error": "Road segment not found"}, status=status.HTTP_404_NOT_FOUND
            )

        if not queryset.exists():
            return Response(
                {"message": "This road segment doesn't have any speed readings"},
                status=status.HTTP_200_OK,
            )

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


@extend_schema(
    summary="Creates speed readings",
    description="(Requires Admin Privileges) The user can create a new speed reading.",
    auth=[{"BearerAuth": []}],
    request=CreateOrUpdateRoadSegmentSerializer,
    responses={200: MessageSerializer, 400: ErrorSerializer, 404: ErrorSerializer},
    examples=[
        OpenApiExample(
            "Success creating speed reading",
            value={"message": "Speed reading added successfully"},
            response_only=True,
            status_codes=["200"],
        ),
        OpenApiExample(
            "Invalid road segment ID",
            value={"error": "ID doesn't exist"},
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "No average speed",
            value={"error": "Average speed doesn't exist"},
            response_only=True,
            status_codes=["400"],
        ),
        OpenApiExample(
            "No road segment",
            value={"error": "Road segment not found"},
            response_only=True,
            status_codes=["404"],
        ),
    ],
)
class CreateSpeedReadingView(generics.ListCreateAPIView):
    """
    Handles speed reading creation by accepting a request containing speed reading information.
    Requires admin privileges.

    This view interacts with Django's objects creation backend
    and creates a new speed reading with said information.
    Upon success, it either displays a success message or an error message.
    """
    permission_classes = [IsAdminUser]

    def post(self, request):
        """
        Creates the speed reading based on provided information.

        Expects JSON data containing 'roadSegment' and 'avgSpeed'.

        Args:
            request (rest_framework.request.Request): The incoming HTTP request object.
            Must contain 'roadSegment' and 'avgSpeed' in the data payload.

        Returns:
            Response: A response containing a success message (HTTP 200)
                      if creation fails, or any other error arises, it throws an error
                      response (HTTP 400) instead.
                      Otherwise, if the specified road segment is not found, it throws
                      an error responsee (HTTP 404).
        """

        road_id = request.data.get("roadSegment")
        average_speed = request.data.get("avgSpeed")

        if not road_id:
            return Response(
                {"error": "ID doesn't exist"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        elif not average_speed:
            return Response(
                {"error": "Average speed doesn't exist"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        else:
            road = RoadSegment.objects.filter(id=road_id).first()

            if not road:
                return Response(
                    {"error": "Road segment not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )

            else:
                SpeedReading.objects.create(roadSegment=road, avgSpeed=average_speed)

                return Response(
                    {"message": "Speed reading added successfully"},
                    status=status.HTTP_200_OK,
                )


@extend_schema(
    summary="Updates speed readings",
    description="(Requires Admin Privileges) The user can update existing speed readings.",
    auth=[{"BearerAuth": []}],
    request=CreateOrUpdateSpeedReadingSerializer,
    parameters=[
        OpenApiParameter(
            name="id",
            type=OpenApiTypes.INT,
            location=OpenApiParameter.PATH,
            description="ID of the road segment to update",
        )
    ],
    responses={200: MessageSerializer, 404: ErrorSerializer},
)
class UpdateSpeedReadingView(generics.UpdateAPIView):
    """
    Handles speed reading updating.
    Requires admin privileges.

    This view interacts with Django's object updating backend
    and updates an existing road segment based on said information.
    Upon success, it displays the updated road segment.
    """
    permission_classes = [IsAdminUser]

    queryset = SpeedReading.objects.all()
    serializer_class = SpeedReadingSerializer
    lookup_field = "id"


@extend_schema(
    summary="Deletes speed readings",
    description="(Requires Admin Privileges) The user can delete existing speed readings.",
    auth=[{"BearerAuth": []}],
    parameters=[
        OpenApiParameter(
            name="id",
            type=OpenApiTypes.INT,
            location=OpenApiParameter.PATH,
            description="ID of the road segment to delete",
        )
    ],
    responses={200: MessageSerializer, 404: ErrorSerializer},
)
class DeleteSpeedReadingView(generics.DestroyAPIView):
    """
    Handles speed reading deletion.
    Requires admin privileges.

    This view interacts with Django's object deletion backend
    and deletes an existing speed reading based on said information.
    Upon success, it displays a success code.
    """
    permission_classes = [IsAdminUser]

    queryset = SpeedReading.objects.all()
    lookup_field = "id"


@extend_schema(
    summary="Reads speed readings per road segment",
    description="The user can read speed readings, by a specific road segment.",
    parameters=[
        OpenApiParameter(
            name="id",
            type=OpenApiTypes.INT,
            location=OpenApiParameter.PATH,
            description="ID of the road segment to use",
        )
    ],
    responses={200: CountSerializer, 404: ErrorSerializer},
    examples=[
        OpenApiExample(
            "Success creating speed reading",
            value={"message": "Speed reading added successfully"},
            response_only=True,
            status_codes=["200"],
        ),
        OpenApiExample(
            "No road segment",
            value={"error": "Road segment with requested ID does not exist"},
            response_only=True,
            status_codes=["404"],
        ),
    ],
)
class ReadingCountPerRoadSegmentView(APIView):
    """
    Handles displaying a speed reading count per road segment.

    This view interacts with Django's objects and shows a count of speed readings
    per road segment on the database.
    Upon success, it displays a JSON variable containing a integer.
    """
    serializer_class = SpeedReadingSerializer

    def get(self, request, id):
        """
        Creates the speed reading count based on provided information.

        Args:
           **kwargs (dict): Dictionary of keyword arguments automatically passed
             by the URL routing system (e.g., 'id', 'pk'). The road segment ID is accessed via self.kwargs["id"].

        Returns:
            Response: A response containing the count integer (HTTP 200)
                      if road segment is not found it throws an error
                      response (HTTP 404) instead.
        """
        objects = SpeedReading.objects.filter(roadSegment_id=id)

        if objects:
            return Response({"count": objects.count()}, status=status.HTTP_200_OK)
        else:
            return Response(
                {"error": "Road segment with requested ID does not exist"},
                status=status.HTTP_404_NOT_FOUND,
            )


@extend_schema(
    summary="Reads road segments, by traffic intensity level",
    description="The user can read road segments, by the latest traffic intensity level registered.",
    responses={200: ResultRoadSegmentSerializer, 400: ErrorSerializer},
    examples=[
        OpenApiExample(
            "No road segment",
            value={"error": "Invalid intensity (High, Medium, Low)"},
            response_only=True,
            status_codes=["400"],
        ),
    ],
)
class RoadSegmentsByTrafficView(APIView):
    """
    Handles displaying road segments per traffic view category.

    This view interacts with Django's objects and shows all the road segments
    adhering to a particular traffic view category.
    Upon success, it displays a JSON list containing the aformentioned road segments.
    """
    def get(self, request):
        """
        Displays a road segment list based on a traffic intensity level.

        Args:
            request (rest_framework.request.Request): The incoming HTTP request object.
            Must contain 'intensity' in the data payload.

        Returns:
            Response: A response containing a road segment list (HTTP 200)
                      if 'intensity' is not found or isn't valid, it throws
                      an error response (HTTP 400) instead.
        """

        intensity = request.data.get("intensity")

        # Intensity validation
        if intensity not in ["High", "Medium", "Low"]:
            return Response(
                {"error": "Invalid intensity (High, Medium, Low)"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Subquery: latest reading per road
        latest_reading = SpeedReading.objects.filter(
            roadSegment=OuterRef("pk")
        ).order_by("-dateTime")

        roads = RoadSegment.objects.annotate(
            latest_intensity=Subquery(
                latest_reading.values("trafficIntensity")[:1]
            )
        ).filter(latest_intensity=intensity)

        serializer = RoadSegmentSerializer(roads, many=True)
        return Response(serializer.data)
