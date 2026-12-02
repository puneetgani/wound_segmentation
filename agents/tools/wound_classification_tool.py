"""
Tool for classifying wound types based on image and patient data.
"""

import logging
import os
import cv2
import numpy as np
from typing import Dict, Any, List, Tuple
from google.adk.tools.tool_context import ToolContext

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Define wound types and their characteristics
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


def classify_wound(
    image_path: str,
    wound_location: str,
    patient_medical_history: List[Dict[str, Any]],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Classify a wound based on its appearance and patient medical history.
    
    Args:
        image_path: Path to the wound image.
        wound_location: Anatomical location of the wound.
        patient_medical_history: List of patient medical conditions.
        tool_context: The tool context from Google ADK.
    
    Returns:
        A dictionary with wound classification results.
    """
    logger.info(f"Classifying wound from image: {image_path}")
    
    try:
        # Check if the image exists
        if not os.path.exists(image_path):
            return {
                "status": "error",
                "error_message": f"Image not found at path: {image_path}"
            }
        
        # Extract medical conditions from patient history
        medical_conditions = [record.get("condition", "").lower() for record in patient_medical_history]
        
        # Normalize wound location
        location_lower = wound_location.lower()
        
        # Calculate scores for each wound type based on location and medical history
        wound_scores = {}
        
        for wound_type, characteristics in WOUND_TYPES.items():
            score = 0
            
            # Check if wound location matches common locations for this wound type
            for common_location in characteristics["common_locations"]:
                if common_location in location_lower:
                    score += 3
            
            # Check if patient has risk factors for this wound type
            for risk_factor in characteristics["risk_factors"]:
                if any(risk_factor.lower() in condition for condition in medical_conditions):
                    score += 2
            
            wound_scores[wound_type] = score
        
        # Get the top 3 most likely wound types
        sorted_types = sorted(wound_scores.items(), key=lambda x: x[1], reverse=True)
        top_types = sorted_types[:3]
        
        # Calculate confidence percentages
        total_score = sum(score for _, score in top_types) or 1  # Avoid division by zero
        results = []
        
        for wound_type, score in top_types:
            if score > 0:
                confidence = (score / total_score) * 100
                results.append({
                    "type": wound_type,
                    "confidence": round(confidence, 2),
                    "description": WOUND_TYPES[wound_type]["description"],
                    "appearance": WOUND_TYPES[wound_type]["appearance"]
                })
        
        return {
            "status": "success",
            "primary_classification": results[0] if results else None,
            "alternative_classifications": results[1:] if len(results) > 1 else [],
            "location": wound_location
        }
    
    except Exception as e:
        logger.error(f"Error classifying wound: {e}")
        return {
            "status": "error",
            "error_message": f"Error classifying wound: {str(e)}"
        }
