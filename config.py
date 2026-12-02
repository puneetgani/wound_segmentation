"""
Configuration settings for the wound assessment application.
"""

import os
from typing import Dict, Any

# Application name
APP_NAME = "wound_assessment_app"

# Database configuration
DB_CONFIG = {
    "dbname": os.environ.get("WOUND_DB_NAME", "wound_assessment"),
    "user": os.environ.get("WOUND_DB_USER", "postgres"),
    "password": os.environ.get("WOUND_DB_PASSWORD", "postgres"),
    "host": os.environ.get("WOUND_DB_HOST", "localhost"),
    "port": os.environ.get("WOUND_DB_PORT", "5432"),
}

# Google ADK configuration
ADK_CONFIG = {
    # Set your Google API key here or use environment variable
    "api_key": os.environ.get("GOOGLE_API_KEY", ""),
}

# Paths configuration
PATHS = {
    "uploads": os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads"),
    "temp": os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp"),
}

# Create directories if they don't exist
for path in PATHS.values():
    os.makedirs(path, exist_ok=True)

# Wound types and their characteristics
WOUND_TYPES = {
    "diabetic_ulcer": {
        "description": "Diabetic ulcers are open sores or wounds that occur in approximately 15% of patients with diabetes. They typically occur on the bottom of the foot.",
        "common_locations": ["foot", "toe", "heel", "ankle"],
        "risk_factors": ["diabetes", "neuropathy", "poor circulation", "foot deformities"],
        "appearance": "Often painless, may have a red appearance with surrounding callused skin. Can be deep and may expose underlying tissues."
    },
    "pressure_ulcer": {
        "description": "Pressure ulcers (also known as bedsores or pressure sores) are injuries to skin and underlying tissue resulting from prolonged pressure on the skin.",
        "common_locations": ["sacrum", "coccyx", "heel", "hip", "ankle", "shoulder", "back", "elbow"],
        "risk_factors": ["immobility", "poor nutrition", "decreased sensation", "advanced age"],
        "appearance": "Can range from red, unbroken skin to deep wounds that reach into muscle and bone. May appear as blisters or open craters."
    },
    "venous_ulcer": {
        "description": "Venous ulcers are wounds that develop on the legs as a result of poor blood circulation in the veins, often due to venous insufficiency.",
        "common_locations": ["ankle", "lower leg", "calf"],
        "risk_factors": ["venous insufficiency", "varicose veins", "deep vein thrombosis", "obesity", "advanced age"],
        "appearance": "Shallow, irregularly shaped with well-defined borders. Base may be red with yellow fibrinous tissue. Surrounding skin may be discolored or hardened."
    },
    "arterial_ulcer": {
        "description": "Arterial ulcers occur due to poor blood flow in the arteries, resulting in tissue death and ulceration.",
        "common_locations": ["toes", "foot", "ankle", "lower leg"],
        "risk_factors": ["peripheral arterial disease", "smoking", "diabetes", "hypertension", "high cholesterol"],
        "appearance": "Well-defined, round or oval shape with a pale wound bed. May have minimal exudate and can be extremely painful."
    },
    "surgical_wound": {
        "description": "Surgical wounds are incisions made during surgery that are healing.",
        "common_locations": ["abdomen", "chest", "limbs", "back"],
        "risk_factors": ["recent surgery", "infection", "poor nutrition", "immunosuppression"],
        "appearance": "Clean, straight incision line that may be closed with sutures, staples, or adhesive. May have some redness and swelling during normal healing."
    },
    "burn": {
        "description": "Burns are tissue damage caused by heat, chemicals, electricity, sunlight, or radiation.",
        "common_locations": ["hands", "arms", "face", "legs", "feet"],
        "risk_factors": ["exposure to heat", "chemical exposure", "electrical accidents"],
        "appearance": "Varies by degree: first-degree (red, painful), second-degree (blisters, very painful), third-degree (white/charred, may be painless due to nerve damage)."
    },
    "laceration": {
        "description": "Lacerations are tears in the skin caused by trauma.",
        "common_locations": ["hands", "arms", "legs", "face", "scalp"],
        "risk_factors": ["trauma", "accidents", "sharp objects"],
        "appearance": "Irregular, jagged edges with variable depth. May have visible bleeding or blood clots."
    },
    "abrasion": {
        "description": "Abrasions are superficial wounds caused by the skin rubbing against a rough surface.",
        "common_locations": ["knees", "elbows", "hands", "face"],
        "risk_factors": ["falls", "sports injuries", "road accidents"],
        "appearance": "Superficial, may cover a large area. Often has a raw, red appearance and may ooze small amounts of blood or clear fluid."
    }
}
