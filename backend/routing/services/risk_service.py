
"""
Weather risk classification based on the Spotter AI assessment.

All input weather values are converted to the units
used in the assessment before classification.
"""

# Unit conversion constants
MPH_TO_KMH = 1.609344
MM_TO_INCHES = 1 / 25.4


def classify_weather_risk(
    wind_speed_mph: float,
    rain_inches_per_hour: float,
    snow_inches_per_hour: float,
    load_weight_lb: float,
) -> dict:
    """
    Classify weather risk using the exact assessment rules.

    Returns:
        wind_risk
        rain_risk
        snow_risk
        overall_risk
        reasons
    """

    if load_weight_lb < 0:
        raise ValueError("Load weight cannot be negative.")

    if wind_speed_mph < 0:
        raise ValueError("Wind speed cannot be negative.")

    if rain_inches_per_hour < 0:
        raise ValueError("Rain cannot be negative.")

    if snow_inches_per_hour < 0:
        raise ValueError("Snow cannot be negative.")

    # -----------------------------------------
    # WIND CLASSIFICATION
    # -----------------------------------------

    if wind_speed_mph >= 55:
        wind_risk = "NO_TRAVEL"

    elif wind_speed_mph >= 45:
        wind_risk = "SEVERE"

    elif wind_speed_mph >= 35:
        wind_risk = "HIGH"

    elif wind_speed_mph >= 25:
        wind_risk = "MODERATE"

    else:
        wind_risk = "LOW"

    # -----------------------------------------
    # RAIN CLASSIFICATION
    # -----------------------------------------

    if rain_inches_per_hour > 1.00:
        rain_risk = "NO_TRAVEL"

    elif rain_inches_per_hour >= 0.50:
        rain_risk = "SEVERE"

    elif rain_inches_per_hour >= 0.25:
        rain_risk = "HIGH"

    elif rain_inches_per_hour >= 0.10:
        rain_risk = "MODERATE"

    else:
        rain_risk = "LOW"

    # -----------------------------------------
    # SNOW CLASSIFICATION
    # -----------------------------------------

    if snow_inches_per_hour > 3.0:
        snow_risk = "NO_TRAVEL"

    elif snow_inches_per_hour >= 2.0:
        snow_risk = "SEVERE"

    elif snow_inches_per_hour >= 1.0:
        snow_risk = "HIGH"

    elif snow_inches_per_hour >= 0.5:
        snow_risk = "MODERATE"

    else:
        snow_risk = "LOW"

    # -----------------------------------------
    # LOAD-BASED RULES
    # -----------------------------------------

    reasons = []

    if wind_speed_mph >= 55:
        reasons.append(
            "Wind is 55 mph or higher: No Travel for any load."
        )

    elif 45 <= wind_speed_mph < 55 and load_weight_lb > 30000:
        wind_risk = "NO_TRAVEL"
        reasons.append(
            "Wind is 45-54 mph and load exceeds 30,000 lb."
        )

    elif 35 <= wind_speed_mph < 45 and load_weight_lb > 40000:
        wind_risk = "SEVERE"
        reasons.append(
            "Wind is 35-44 mph and load exceeds 40,000 lb."
        )

    # -----------------------------------------
    # OVERALL CHECKPOINT RISK
    # -----------------------------------------

    risk_order = {
        "LOW": 0,
        "MODERATE": 1,
        "HIGH": 2,
        "SEVERE": 3,
        "NO_TRAVEL": 4,
    }

    overall_risk = max(
        [wind_risk, rain_risk, snow_risk],
        key=lambda risk: risk_order[risk],
    )

    return {
        "wind_risk": wind_risk,
        "rain_risk": rain_risk,
        "snow_risk": snow_risk,
        "overall_risk": overall_risk,
        "reasons": reasons,
    }
