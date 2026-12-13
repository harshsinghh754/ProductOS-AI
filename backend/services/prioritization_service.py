
def calculate_rice(reach, impact, confidence, effort):

    if reach < 0:
        raise ValueError("Reach cannot be negative")

    if impact < 0:
        raise ValueError("Impact cannot be negative")

    if not 0 <= confidence <= 100:
        raise ValueError("Confidence must be between 0 and 100")

    if effort <= 0:
        raise ValueError("Effort must be greater than zero")

    score = (
        reach * impact * (confidence / 100)
    ) / effort

    return round(score, 2)


def prioritize_features(features):

    ranked_features = []

    for feature in features:

        score = calculate_rice(
            reach=feature["reach"],
            impact=feature["impact"],
            confidence=feature["confidence"],
            effort=feature["effort"]
        )

        ranked_features.append({
            **feature,
            "rice_score": score
        })

    ranked_features.sort(
        key=lambda item: item["rice_score"],
        reverse=True
    )

    for index, feature in enumerate(ranked_features):
        feature["priority_rank"] = index + 1

    return ranked_features
