from rest_framework import serializers


class PlanRequestSerializer(serializers.Serializer):
    origin = serializers.CharField(max_length=200)
    destination = serializers.CharField(max_length=200)
    departure = serializers.DateTimeField()
    load_weight = serializers.IntegerField(min_value=0, max_value=200000)
    interval_miles = serializers.ChoiceField(choices=[10, 25, 50], default=25)


class HeatmapRequestSerializer(serializers.Serializer):
    departure = serializers.DateTimeField()
    points = serializers.ListField(
        child=serializers.ListField(child=serializers.FloatField(min_value=-180, max_value=180), min_length=2, max_length=2),
        min_length=1,
        max_length=1000,
    )
