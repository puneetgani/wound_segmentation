"""
Tool for assessing wound healing progress based on sequential assessments.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import numpy as np
from google.adk.tools.tool_context import ToolContext

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def assess_healing(
    wound_assessments: List[Dict[str, Any]],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Assess wound healing progress based on sequential assessments.
    
    Args:
        wound_assessments: List of wound assessment records in chronological order.
        tool_context: The tool context from Google ADK.
    
    Returns:
        A dictionary with healing assessment results.
    """
    logger.info(f"Assessing healing progress for {len(wound_assessments)} assessments")
    
    try:
        # Check if there are enough assessments to analyze
        if not wound_assessments or len(wound_assessments) < 2:
            return {
                "status": "error",
                "error_message": "At least two assessments are required to analyze healing progress"
            }
        
        # Sort assessments by date (newest first)
        sorted_assessments = sorted(
            wound_assessments,
            key=lambda x: datetime.strptime(x.get("assessment_date", "1900-01-01"), "%Y-%m-%d"),
            reverse=True
        )
        
        # Get the two most recent assessments
        current = sorted_assessments[0]
        previous = sorted_assessments[1]
        
        # Calculate changes in key metrics
        size_change = calculate_percentage_change(previous.get("size", 0), current.get("size", 0))
        depth_change = calculate_percentage_change(previous.get("depth", 0), current.get("depth", 0))
        
        # Determine color progression
        color_progression = assess_color_progression(
            previous.get("color", ""),
            current.get("color", "")
        )
        
        # Determine exudate progression
        exudate_progression = assess_exudate_progression(
            previous.get("exudate", ""),
            current.get("exudate", "")
        )
        
        # Determine pain progression
        pain_change = current.get("pain_level", 0) - previous.get("pain_level", 0)
        
        # Calculate overall healing score
        healing_score = calculate_healing_score(
            size_change,
            depth_change,
            color_progression["score"],
            exudate_progression["score"],
            pain_change
        )
        
        # Determine healing status
        healing_status = determine_healing_status(healing_score)
        
        # Generate healing trend over all available assessments
        healing_trend = generate_healing_trend(sorted_assessments)
        
        return {
            "status": "success",
            "current_assessment_date": current.get("assessment_date"),
            "previous_assessment_date": previous.get("assessment_date"),
            "size_change": {
                "percentage": size_change,
                "interpretation": "Improving" if size_change < 0 else "Worsening" if size_change > 0 else "Stable"
            },
            "depth_change": {
                "percentage": depth_change,
                "interpretation": "Improving" if depth_change < 0 else "Worsening" if depth_change > 0 else "Stable"
            },
            "color_progression": color_progression,
            "exudate_progression": exudate_progression,
            "pain_change": {
                "value": pain_change,
                "interpretation": "Improving" if pain_change < 0 else "Worsening" if pain_change > 0 else "Stable"
            },
            "healing_score": healing_score,
            "healing_status": healing_status,
            "healing_trend": healing_trend,
            "days_monitored": calculate_days_monitored(sorted_assessments)
        }
    
    except Exception as e:
        logger.error(f"Error assessing healing: {e}")
        return {
            "status": "error",
            "error_message": f"Error assessing healing: {str(e)}"
        }


def calculate_percentage_change(previous: float, current: float) -> float:
    """
    Calculate percentage change between two values.
    
    Args:
        previous: Previous value.
        current: Current value.
    
    Returns:
        Percentage change (negative means improvement for wound metrics).
    """
    if previous == 0:
        return 0 if current == 0 else 100
    
    return ((current - previous) / previous) * 100


def assess_color_progression(previous_color: str, current_color: str) -> Dict[str, Any]:
    """
    Assess the progression of wound color.
    
    Args:
        previous_color: Previous wound color.
        current_color: Current wound color.
    
    Returns:
        Dictionary with color progression assessment.
    """
    # Define color progression (worst to best)
    color_ranking = {
        "black": 0,
        "yellow/black": 1,
        "yellow": 2,
        "red/yellow": 3,
        "red": 4,
        "pink/red": 5,
        "pink": 6
    }
    
    # Normalize colors
    prev_color_lower = previous_color.lower()
    curr_color_lower = current_color.lower()
    
    # Get rankings
    prev_rank = color_ranking.get(prev_color_lower, -1)
    curr_rank = color_ranking.get(curr_color_lower, -1)
    
    # If colors are not in our ranking system
    if prev_rank == -1 or curr_rank == -1:
        return {
            "status": "unchanged",
            "description": "Color change cannot be assessed",
            "score": 0
        }
    
    # Calculate change
    rank_change = curr_rank - prev_rank
    
    if rank_change > 0:
        return {
            "status": "improving",
            "description": f"Color progressing from {previous_color} to {current_color} indicates improving tissue health",
            "score": rank_change
        }
    elif rank_change < 0:
        return {
            "status": "worsening",
            "description": f"Color regressing from {previous_color} to {current_color} indicates deteriorating tissue health",
            "score": rank_change
        }
    else:
        return {
            "status": "stable",
            "description": f"Color remains {current_color}",
            "score": 0
        }


def assess_exudate_progression(previous_exudate: str, current_exudate: str) -> Dict[str, Any]:
    """
    Assess the progression of wound exudate.
    
    Args:
        previous_exudate: Previous exudate level.
        current_exudate: Current exudate level.
    
    Returns:
        Dictionary with exudate progression assessment.
    """
    # Define exudate progression (worst to best)
    exudate_ranking = {
        "heavy": 0,
        "moderate": 1,
        "minimal": 2,
        "none": 3
    }
    
    # Normalize exudate levels
    prev_exudate_lower = previous_exudate.lower()
    curr_exudate_lower = current_exudate.lower()
    
    # Get rankings
    prev_rank = exudate_ranking.get(prev_exudate_lower, -1)
    curr_rank = exudate_ranking.get(curr_exudate_lower, -1)
    
    # If exudate levels are not in our ranking system
    if prev_rank == -1 or curr_rank == -1:
        return {
            "status": "unchanged",
            "description": "Exudate change cannot be assessed",
            "score": 0
        }
    
    # Calculate change
    rank_change = curr_rank - prev_rank
    
    if rank_change > 0:
        return {
            "status": "improving",
            "description": f"Exudate decreasing from {previous_exudate} to {current_exudate}",
            "score": rank_change
        }
    elif rank_change < 0:
        return {
            "status": "worsening",
            "description": f"Exudate increasing from {previous_exudate} to {current_exudate}",
            "score": rank_change
        }
    else:
        return {
            "status": "stable",
            "description": f"Exudate remains {current_exudate}",
            "score": 0
        }


def calculate_healing_score(
    size_change: float,
    depth_change: float,
    color_score: int,
    exudate_score: int,
    pain_change: int
) -> float:
    """
    Calculate an overall healing score based on multiple factors.
    
    Args:
        size_change: Percentage change in wound size.
        depth_change: Percentage change in wound depth.
        color_score: Score from color progression assessment.
        exudate_score: Score from exudate progression assessment.
        pain_change: Change in pain level.
    
    Returns:
        Overall healing score (-10 to 10, with positive being improvement).
    """
    # Convert size and depth changes to scores (-3 to 3)
    size_score = 0
    if size_change <= -20:  # Significant improvement
        size_score = 3
    elif size_change <= -10:  # Moderate improvement
        size_score = 2
    elif size_change < 0:  # Slight improvement
        size_score = 1
    elif size_change == 0:  # No change
        size_score = 0
    elif size_change <= 10:  # Slight worsening
        size_score = -1
    elif size_change <= 20:  # Moderate worsening
        size_score = -2
    else:  # Significant worsening
        size_score = -3
    
    depth_score = 0
    if depth_change <= -20:  # Significant improvement
        depth_score = 3
    elif depth_change <= -10:  # Moderate improvement
        depth_score = 2
    elif depth_change < 0:  # Slight improvement
        depth_score = 1
    elif depth_change == 0:  # No change
        depth_score = 0
    elif depth_change <= 10:  # Slight worsening
        depth_score = -1
    elif depth_change <= 20:  # Moderate worsening
        depth_score = -2
    else:  # Significant worsening
        depth_score = -3
    
    # Convert pain change to score (-2 to 2)
    pain_score = 0
    if pain_change <= -2:  # Significant improvement
        pain_score = 2
    elif pain_change < 0:  # Slight improvement
        pain_score = 1
    elif pain_change == 0:  # No change
        pain_score = 0
    elif pain_change == 1:  # Slight worsening
        pain_score = -1
    else:  # Significant worsening
        pain_score = -2
    
    # Calculate weighted score
    # Size and depth are most important (weight 3)
    # Color and exudate are next (weight 2)
    # Pain is least important but still significant (weight 1)
    weighted_score = (
        (size_score * 3) +
        (depth_score * 3) +
        (color_score * 2) +
        (exudate_score * 2) +
        (pain_score * 1)
    )
    
    # Normalize to -10 to 10 scale
    max_possible_score = 3*3 + 3*3 + 3*2 + 3*2 + 2*1  # 29
    normalized_score = (weighted_score / max_possible_score) * 10
    
    return round(normalized_score, 1)


def determine_healing_status(healing_score: float) -> Dict[str, Any]:
    """
    Determine healing status based on the healing score.
    
    Args:
        healing_score: Overall healing score.
    
    Returns:
        Dictionary with healing status assessment.
    """
    if healing_score >= 7:
        return {
            "status": "excellent_improvement",
            "description": "The wound is showing excellent improvement across multiple indicators."
        }
    elif healing_score >= 4:
        return {
            "status": "good_improvement",
            "description": "The wound is showing good improvement."
        }
    elif healing_score >= 1:
        return {
            "status": "slight_improvement",
            "description": "The wound is showing slight improvement."
        }
    elif healing_score > -1:
        return {
            "status": "stable",
            "description": "The wound condition appears stable with minimal changes."
        }
    elif healing_score > -4:
        return {
            "status": "slight_deterioration",
            "description": "The wound is showing slight deterioration."
        }
    elif healing_score > -7:
        return {
            "status": "concerning_deterioration",
            "description": "The wound is showing concerning deterioration that requires attention."
        }
    else:
        return {
            "status": "significant_deterioration",
            "description": "The wound is showing significant deterioration that requires immediate intervention."
        }


def generate_healing_trend(assessments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Generate a trend of key metrics over time.
    
    Args:
        assessments: List of wound assessments sorted by date (newest first).
    
    Returns:
        List of dictionaries with trend data points.
    """
    # Reverse to get chronological order (oldest first)
    chronological = list(reversed(assessments))
    
    trend = []
    for assessment in chronological:
        trend.append({
            "date": assessment.get("assessment_date"),
            "size": assessment.get("size"),
            "depth": assessment.get("depth"),
            "color": assessment.get("color"),
            "exudate": assessment.get("exudate"),
            "pain_level": assessment.get("pain_level")
        })
    
    return trend


def calculate_days_monitored(assessments: List[Dict[str, Any]]) -> int:
    """
    Calculate the number of days the wound has been monitored.
    
    Args:
        assessments: List of wound assessments sorted by date (newest first).
    
    Returns:
        Number of days between first and last assessment.
    """
    if len(assessments) < 2:
        return 0
    
    try:
        newest_date = datetime.strptime(assessments[0].get("assessment_date", ""), "%Y-%m-%d")
        oldest_date = datetime.strptime(assessments[-1].get("assessment_date", ""), "%Y-%m-%d")
        
        days_diff = (newest_date - oldest_date).days
        return max(0, days_diff)
    except:
        return 0
