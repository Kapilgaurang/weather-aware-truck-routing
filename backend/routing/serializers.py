
from rest_framework import serializers


class RouteRequestSerializer(serializers.Serializer):
    origin = serializers.CharField(
        required=True,
        max_length=255,
        trim_whitespace=True
    )

    destination = serializers.CharField(
        required=True,
        max_length=255,
        trim_whitespace=True
    )

    departure_time = serializers.DateTimeField(
        required=True
    )

    load_weight_lb = serializers.FloatField(
        required=True,
        min_value=0
    )

    checkpoint_interval_miles = serializers.ChoiceField(
        choices=[10, 25, 50],
        default=10
    )

    def validate(self, attrs):
        # Origin and destination must be different
        if attrs["origin"].lower() == attrs["destination"].lower():
            raise serializers.ValidationError(
                "Origin and destination cannot be the same."
            )

        # Departure time must include a timezone
        departure_time = attrs["departure_time"]

        if (
            departure_time.tzinfo is None
            or departure_time.utcoffset() is None
        ):
            raise serializers.ValidationError({
                "departure_time": (
                    "Please provide a timezone-aware date and time."
                )
            })

        return attrs
