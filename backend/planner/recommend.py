from .risk import HIGH, NO_TRAVEL, SEVERE


def summarize_route(checkpoints):
    no_travel_miles = severe_miles = high_miles = 0
    risk_miles = total_miles = 0

    for checkpoint in checkpoints:
        # Yaseen : unknown weather is treated like High, never as safe
        risk = HIGH if checkpoint["risk"] is None else checkpoint["risk"]
        miles = checkpoint["segment_miles"]

        if risk == NO_TRAVEL:
            no_travel_miles += miles
        elif risk == SEVERE:
            severe_miles += miles
        elif risk == HIGH:
            high_miles += miles

        risk_miles += risk * miles
        total_miles += miles

    return {
        "no_travel_miles": round(no_travel_miles, 1),
        "severe_miles": round(severe_miles, 1),
        "high_miles": round(high_miles, 1),
        "avg_risk": round(risk_miles / total_miles, 2) if total_miles else 0,
    }


def ranking_key(route):
    summary = route["summary"]
    return (
        summary["no_travel_miles"],
        summary["severe_miles"],
        summary["high_miles"],
        summary["avg_risk"],
        route["duration_s"],
    )


def best_route_index(routes):
    return min(range(len(routes)), key=lambda i: ranking_key(routes[i]))
