LOW, MODERATE, HIGH, SEVERE, NO_TRAVEL = 0, 1, 2, 3, 4


def wind_level(mph):
    if mph >= 55:
        return NO_TRAVEL
    if mph >= 45:
        return SEVERE
    if mph >= 35:
        return HIGH
    if mph >= 25:
        return MODERATE
    return LOW


def rain_level(inches_per_hour):
    if inches_per_hour > 1.00:
        return NO_TRAVEL
    if inches_per_hour >= 0.50:
        return SEVERE
    if inches_per_hour >= 0.25:
        return HIGH
    if inches_per_hour >= 0.10:
        return MODERATE
    return LOW


def snow_level(inches_per_hour):
    if inches_per_hour > 3.0:
        return NO_TRAVEL
    if inches_per_hour >= 2.0:
        return SEVERE
    if inches_per_hour >= 1.0:
        return HIGH
    if inches_per_hour >= 0.5:
        return MODERATE
    return LOW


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
        score(wind_mph, [25, 35, 45, 55]),
        score(rain_in, [0.10, 0.25, 0.50, 1.00]),
        score(snow_in, [0.5, 1.0, 2.0, 3.0]),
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
