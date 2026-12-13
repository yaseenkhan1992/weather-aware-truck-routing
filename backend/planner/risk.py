LOW, MODERATE, HIGH, SEVERE, NO_TRAVEL = 0, 1, 2, 3, 4

# Yaseen : where Moderate, High, Severe and No Travel start
WIND_LIMITS = [25, 35, 45, 55]
RAIN_LIMITS = [0.10, 0.25, 0.50, 1.00]
SNOW_LIMITS = [0.5, 1.0, 2.0, 3.0]


def wind_level(mph):
    return sum(mph >= limit for limit in WIND_LIMITS)


def precipitation_level(inches_per_hour, limits):
    # Yaseen : for rain and snow, exactly the last limit is still Severe
    if inches_per_hour > limits[-1]:
        return NO_TRAVEL
    return sum(inches_per_hour >= limit for limit in limits[:-1])


def rain_level(inches_per_hour):
    return precipitation_level(inches_per_hour, RAIN_LIMITS)


def snow_level(inches_per_hour):
    return precipitation_level(inches_per_hour, SNOW_LIMITS)


def load_level(mph, load_lb):
    if mph >= 55:
        return NO_TRAVEL
    if mph >= 45 and load_lb > 30000:
        return NO_TRAVEL
    if mph >= 35 and load_lb > 40000:
        return SEVERE
    return LOW


def score(value, limits):
    """0 to 4 with decimals: 1 is where Moderate starts, 4 is where No Travel starts."""
    lower = 0
    for level, limit in enumerate(limits):
        if value < limit:
            return level + (value - lower) / (limit - lower)
        lower = limit
    return len(limits)


def weather_score(wind_mph, rain_in, snow_in):
    # Yaseen : the heatmap needs smooth values, the risk levels alone would look blocky
    if wind_mph is None or rain_in is None or snow_in is None:
        return None
    worst = max(
        score(wind_mph, WIND_LIMITS),
        score(rain_in, RAIN_LIMITS),
        score(snow_in, SNOW_LIMITS),
    )
    return round(worst, 2)


def checkpoint_risk(wind_mph, rain_in, snow_in, load_lb):
    # Yaseen : missing weather is Unknown (None), not Low
    if wind_mph is None or rain_in is None or snow_in is None:
        return None
    return max(
        wind_level(wind_mph),
        rain_level(rain_in),
        snow_level(snow_in),
        load_level(wind_mph, load_lb),
    )
