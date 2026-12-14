
"""
Route recommendation engine for Spotter AI.

Priorities:
1. Fewest Severe miles.
2. Fewest High miles.
3. Lowest average risk.
4. Shortest travel time.
"""

MILES_TO_KM = 1.609344

RISK_SCORES = {
    "LOW": 0,
    "MODERATE": 1,
    "HIGH": 2,
    "SEVERE": 3,
    "NO_TRAVEL": 4,
}


def score_route(route: dict, checkpoints: list) -> dict:
    """
    Calculate route risk metrics.

    Each checkpoint represents the section since the
    previous checkpoint. The final checkpoint also
    represents the remaining route section.
    """

    route_distance_km = route["distance_km"]
    route_duration_seconds = route["duration_seconds"]

    if route_distance_km <= 0:
        raise ValueError("Route distance must be positive.")

    if not checkpoints:
        raise ValueError("Route must have weather checkpoints.")

    total_miles = route_distance_km / MILES_TO_KM

    severe_miles = 0.0
    high_miles = 0.0
    no_travel_miles = 0.0
    weighted_risk = 0.0
    covered_miles = 0.0

    previous_distance_miles = 0.0
    checkpoint_details = []

    for checkpoint in checkpoints:

        current_distance_miles = (
            checkpoint["distance_from_start_km"] / MILES_TO_KM
        )

        segment_miles = max(
            0.0,
            current_distance_miles - previous_distance_miles,
        )

        risk = checkpoint["risk"]["overall_risk"]

        if risk not in RISK_SCORES:
            raise ValueError(f"Unknown risk level: {risk}")

        if risk == "SEVERE":
            severe_miles += segment_miles

        elif risk == "HIGH":
            high_miles += segment_miles

        elif risk == "NO_TRAVEL":
            no_travel_miles += segment_miles

        weighted_risk += (
            RISK_SCORES[risk] * segment_miles
        )

        covered_miles += segment_miles

        checkpoint_details.append({
            "checkpoint_number": checkpoint["checkpoint_number"],
            "risk": risk,
            "segment_miles": round(segment_miles, 2),
        })

        previous_distance_miles = current_distance_miles

    # Assign the remaining route section to the last checkpoint.
    remaining_miles = max(0.0, total_miles - covered_miles)

    if remaining_miles > 0:
        last_risk = checkpoints[-1]["risk"]["overall_risk"]

        if last_risk == "SEVERE":
            severe_miles += remaining_miles

        elif last_risk == "HIGH":
            high_miles += remaining_miles

        elif last_risk == "NO_TRAVEL":
            no_travel_miles += remaining_miles

        weighted_risk += (
            RISK_SCORES[last_risk] * remaining_miles
        )

        covered_miles += remaining_miles

        checkpoint_details[-1]["segment_miles"] = round(
            checkpoint_details[-1]["segment_miles"]
            + remaining_miles,
            2,
        )

    average_risk = (
        weighted_risk / covered_miles
        if covered_miles > 0
        else 0
    )

    return {
        "route_id": route["route_id"],
        "distance_km": route_distance_km,
        "duration_seconds": route_duration_seconds,
        "duration_minutes": round(
            route_duration_seconds / 60, 2
        ),
        "total_miles": round(total_miles, 2),
        "severe_miles": round(severe_miles, 2),
        "high_miles": round(high_miles, 2),
        "no_travel_miles": round(no_travel_miles, 2),
        "average_risk": round(average_risk, 3),
        "checkpoint_details": checkpoint_details,
        "has_no_travel": no_travel_miles > 0,
    }


def recommend_best_route(scored_routes: list) -> dict:
    """
    Rank routes according to the assessment priorities.

    Routes containing No Travel conditions are placed
    after routes without No Travel conditions.
    """

    if not scored_routes:
        raise ValueError("No routes available for recommendation.")

    ranked_routes = sorted(
        scored_routes,
        key=lambda route: (
            route["has_no_travel"],
            route["severe_miles"],
            route["high_miles"],
            route["average_risk"],
            route["duration_seconds"],
        ),
    )

    safe_routes = [
        route for route in ranked_routes
        if not route["has_no_travel"]
    ]

    return {
        "recommended_route": safe_routes[0] if safe_routes else None,
        "all_routes_ranked": ranked_routes,
        "message": (
            "No safe route available. All routes contain No Travel conditions."
            if not safe_routes
            else "Best route selected using the assessment priorities."
        ),
    }
