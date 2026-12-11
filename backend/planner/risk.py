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
