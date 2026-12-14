
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from routing.services.weather_service import get_weather_forecast


def attach_weather_to_checkpoints(
    checkpoints: list,
    route_distance_km: float,
    route_duration_seconds: float,
    departure_time: datetime,
) -> list:
    """
    Attach estimated-arrival weather and hourly forecast data
    for the next 48 hours to every route checkpoint.
    """

    if route_distance_km <= 0:
        raise ValueError("Route distance must be greater than zero.")

    if route_duration_seconds <= 0:
        raise ValueError("Route duration must be greater than zero.")

    if departure_time.tzinfo is None:
        raise ValueError("Departure time must include a timezone.")

    results = []

    forecast_end = departure_time + timedelta(hours=48)

    for checkpoint in checkpoints:

        checkpoint_distance = checkpoint["distance_from_start_km"]

        if checkpoint_distance > route_distance_km:
            continue

        travel_fraction = checkpoint_distance / route_distance_km

        estimated_arrival = departure_time + timedelta(
            seconds=route_duration_seconds * travel_fraction
        )

        if estimated_arrival > forecast_end:
            raise ValueError(
                "Checkpoint arrival is outside the 0-48 hour forecast window."
            )

        forecast = get_weather_forecast(
            checkpoint["latitude"],
            checkpoint["longitude"],
        )

        timezone_name = forecast.get("timezone")

        if not timezone_name:
            raise RuntimeError("Weather API did not return a timezone.")

        local_timezone = ZoneInfo(timezone_name)
        arrival_local = estimated_arrival.astimezone(local_timezone)

        hourly = forecast["hourly"]
        forecast_times = hourly.get("time", [])

        if not forecast_times:
            raise RuntimeError("No hourly forecast timestamps available.")

        forecast_datetimes = [
            datetime.fromisoformat(value)
            for value in forecast_times
        ]

        arrival_naive = arrival_local.replace(tzinfo=None)

        nearest_index = min(
            range(len(forecast_datetimes)),
            key=lambda index: abs(
                forecast_datetimes[index] - arrival_naive
            ),
        )

        forecast_time = forecast_datetimes[nearest_index]

        # Preserve the original estimated-arrival weather.
        arrival_weather = {
            "temperature_c": hourly["temperature_2m"][nearest_index],
            "precipitation_mm": hourly["precipitation"][nearest_index],
            "rain_mm": hourly["rain"][nearest_index],
            "snowfall_cm": hourly["snowfall"][nearest_index],
            "wind_speed_kmh": hourly["wind_speed_10m"][nearest_index],
            "wind_gusts_kmh": hourly["wind_gusts_10m"][nearest_index],
            "visibility_m": hourly["visibility"][nearest_index],
            "weather_code": hourly["weather_code"][nearest_index],
        }

        # Add forecast samples from departure through 48 hours.
        forecast_hours = []

        for index, forecast_datetime in enumerate(forecast_datetimes):

            forecast_local = forecast_datetime.replace(
                tzinfo=local_timezone
            )

            forecast_utc = forecast_local.astimezone(
                departure_time.tzinfo
            )

            offset_hours = (
                forecast_utc - departure_time
            ).total_seconds() / 3600

            if 0 <= offset_hours <= 48:

                forecast_hours.append({
                    "forecast_time": forecast_utc.isoformat(),
                    "hours_from_departure": round(offset_hours, 2),
                    "temperature_c": hourly["temperature_2m"][index],
                    "precipitation_mm": hourly["precipitation"][index],
                    "rain_mm": hourly["rain"][index],
                    "snowfall_cm": hourly["snowfall"][index],
                    "wind_speed_kmh": hourly["wind_speed_10m"][index],
                    "wind_gusts_kmh": hourly["wind_gusts_10m"][index],
                    "visibility_m": hourly["visibility"][index],
                    "weather_code": hourly["weather_code"][index],
                })

        results.append({
            **checkpoint,
            "estimated_arrival_time": estimated_arrival.isoformat(),
            "forecast_time": forecast_time.isoformat(),
            "weather": arrival_weather,
            "forecast_hours": forecast_hours,
        })

    return results
