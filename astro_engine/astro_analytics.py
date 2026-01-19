from typing import Dict

from astro_engine.models import AstrologicalData, Planets

# 1. Define the Astro Mapping
SIGN_PROPERTIES = {
    "Aries": {"element": "Fire", "modality": "Cardinal"},
    "Taurus": {"element": "Earth", "modality": "Fixed"},
    "Gemini": {"element": "Air", "modality": "Mutable"},
    "Cancer": {"element": "Water", "modality": "Cardinal"},
    "Leo": {"element": "Fire", "modality": "Fixed"},
    "Virgo": {"element": "Earth", "modality": "Mutable"},
    "Libra": {"element": "Air", "modality": "Cardinal"},
    "Scorpio": {"element": "Water", "modality": "Fixed"},
    "Sagittarius": {"element": "Fire", "modality": "Mutable"},
    "Capricorn": {"element": "Earth", "modality": "Cardinal"},
    "Aquarius": {"element": "Air", "modality": "Fixed"},
    "Pisces": {"element": "Water", "modality": "Mutable"},
}


def get_astro_analytics(data: AstrologicalData, weights: Dict[str, int]):
    """
    Calculates weighted totals for Elements and Modalities using
    Planets, Ascendant, and Midheaven.
    """
    # Initialize totals
    scores = {
        "elements": {"Fire": 0, "Earth": 0, "Air": 0, "Water": 0},
        "modalities": {"Cardinal": 0, "Fixed": 0, "Mutable": 0},
    }

    # 1. Process Planetary Bodies
    for name, body in data.planets.bodies.items():
        if name in weights:
            _apply_weights(body.sign, weights[name], scores)

    # 2. Process Ascendant (ASC)
    if "Ascendant" in weights:
        _apply_weights(data.houses.asc.sign, weights["Ascendant"], scores)

    # 3. Process Midheaven (MC)
    if "Midheaven" in weights:
        _apply_weights(data.houses.mc.sign, weights["Midheaven"], scores)

    # 4. Process North Node
    if "North Node" in weights:
        _apply_weights(
            data.planets.bodies["True N.Node"].sign, weights["North Node"], scores
        )

    return scores


def _apply_weights(sign_name: str, weight: int, scores: dict):
    """Helper function to update the scores dictionary based on a sign and weight."""
    if sign_name in SIGN_PROPERTIES:
        props = SIGN_PROPERTIES[sign_name]
        scores["elements"][props["element"]] += weight
        scores["modalities"][props["modality"]] += weight


def get_house_analytics(planets_data: Planets, weights: Dict[str, int]):
    analysis = {
        "Quadrants": {
            "1st Quadrant": 0,
            "2nd Quadrant": 0,
            "3rd Quadrant": 0,
            "4th Quadrant": 0,
        },
        "Hemispheres": {"Oriental": 0, "Occidental": 0},
    }

    for name, body in planets_data.bodies.items():
        if name in weights:
            weight = weights[name]
            h = body.house

            # Quadrant & Hemisphere Logic
            if 1 <= h <= 3:
                analysis["Quadrants"]["1st Quadrant"] += weight
                analysis["Hemispheres"]["Oriental"] += weight
            elif 4 <= h <= 6:
                analysis["Quadrants"]["2nd Quadrant"] += weight
                analysis["Hemispheres"]["Occidental"] += weight
            elif 7 <= h <= 9:
                analysis["Quadrants"]["3rd Quadrant"] += weight
                analysis["Hemispheres"]["Occidental"] += weight
            elif 10 <= h <= 12:
                analysis["Quadrants"]["4th Quadrant"] += weight
                analysis["Hemispheres"]["Oriental"] += weight

    return analysis
