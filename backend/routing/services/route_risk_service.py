
from routing.services.risk_service import classify_weather_risk


KMH_TO_MPH = 1 / 1.609344
MM_TO_INCHES = 1 / 25.4
CM_TO_INCHES = 1 / 2.54


def attach_risk_to_checkpoints(
    weather_checkpoints: list,
    load_weight_lb: float,
) -> list:
    """
    Convert Open-Meteo weather units into assessment units
    and classify risk at every checkpoint.

    Open-Meteo:
        Wind: km/h
        Rain: mm/hour
        Snowfall: cm/hour

    Assessment:
        Wind: mph
        Rain: inches/hour
        Snow: inches/hour
        Load: pounds
    """

    if load_weight_lb < 0:
        raise ValueError("Load weight cannot be negative.")

    results = []

    for checkpoint in weather_checkpoints:

        weather = checkpoint["weather"]

        wind_mph = (
            weather["wind_speed_kmh"] * KMH_TO_MPH
        )

        rain_inches = (
            weather["rain_mm"] * MM_TO_INCHES
        )

        snow_inches = (
            weather["snowfall_cm"] * CM_TO_INCHES
        )

        risk = classify_weather_risk(
            wind_speed_mph=wind_mph,
            rain_inches_per_hour=rain_inches,
            snow_inches_per_hour=snow_inches,
            load_weight_lb=load_weight_lb,
        )

        results.append({
            **checkpoint,
            "weather_in_assessment_units": {
                "wind_mph": round(wind_mph, 2),
                "rain_inches_per_hour": round(rain_inches, 4),
                "snow_inches_per_hour": round(snow_inches, 4),
            },
            "risk": risk,
        })

    return results
