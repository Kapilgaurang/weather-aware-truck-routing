
import logging

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import RouteRequestSerializer

from .services.geocoding import geocode_location
from .services.routing_service import get_alternative_routes
from .services.checkpoint_service import generate_route_checkpoints
from .services.route_weather_service import attach_weather_to_checkpoints
from .services.route_risk_service import attach_risk_to_checkpoints
from .services.recommendation_service import (
    score_route,
    recommend_best_route,
)


logger = logging.getLogger(__name__)


class RouteAnalysisView(APIView):

    def post(self, request):

        serializer = RouteRequestSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "errors": serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        data = serializer.validated_data

        try:
            # Step 1: Geocode origin and destination
            origin = geocode_location(data["origin"])
            destination = geocode_location(data["destination"])

            # Step 2: Get alternative truck routes
            routes = get_alternative_routes(
                origin["latitude"],
                origin["longitude"],
                destination["latitude"],
                destination["longitude"]
            )

            if not routes:
                return Response(
                    {
                        "success": False,
                        "message": "No routes were found."
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            analyzed_routes = []
            scored_routes = []

            # Step 3: Analyze each route
            for route in routes:

                # Handle both possible geometry formats
                geometry = route.get("geometry")

                if isinstance(geometry, dict):
                    coordinates = geometry.get("coordinates")
                else:
                    coordinates = geometry

                if not coordinates:
                    raise ValueError(
                        f"Route {route.get('route_id')} has no geometry."
                    )

                # Generate checkpoints
                checkpoints = generate_route_checkpoints(
                    coordinates,
                    data["checkpoint_interval_miles"]
                )

                # Attach weather forecasts
                weather_checkpoints = attach_weather_to_checkpoints(
                    checkpoints,
                    route["distance_km"],
                    route["duration_seconds"],
                    data["departure_time"]
                )

                # Calculate weather and load risks
                risk_checkpoints = attach_risk_to_checkpoints(
                    weather_checkpoints,
                    data["load_weight_lb"]
                )

                # Score the route
                route_score = score_route(
                    route,
                    risk_checkpoints
                )

                scored_routes.append(route_score)

                analyzed_routes.append({
                    **route,
                    "checkpoints": risk_checkpoints,
                    "analysis": route_score
                })

            # Step 4: Recommend the best route
            recommendation = recommend_best_route(scored_routes)

            # Step 5: Return the complete result
            return Response(
                {
                    "success": True,
                    "origin": origin,
                    "destination": destination,
                    "departure_time": data["departure_time"].isoformat(),
                    "load_weight_lb": data["load_weight_lb"],
                    "checkpoint_interval_miles": (
                        data["checkpoint_interval_miles"]
                    ),
                    "routes": analyzed_routes,
                    "recommendation": recommendation
                },
                status=status.HTTP_200_OK
            )

        except ValueError as error:
            logger.exception("Route analysis validation failed")

            return Response(
                {
                    "success": False,
                    "message": str(error)
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        except Exception:
            logger.exception("Route analysis failed")

            return Response(
                {
                    "success": False,
                    "message": (
                        "Route analysis failed. Please check the "
                        "backend logs for details."
                    )
                },
                status=status.HTTP_502_BAD_GATEWAY
            )
