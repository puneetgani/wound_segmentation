"""
Tool for fetching patient data from the PostgreSQL database.
"""

import logging
from typing import Dict, Any, Optional
from google.adk.tools.tool_context import ToolContext
from db.database import (
    get_patient_by_id,
    get_patient_medical_history,
    get_patient_medications,
    get_patient_allergies,
    get_patient_wound_records,
    get_wound_assessments,
    get_complete_patient_data
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_patient_info(patient_id: int, tool_context: ToolContext) -> Dict[str, Any]:
    """
    Fetch basic patient information from the database.
    
    Args:
        patient_id: The ID of the patient.
        tool_context: The tool context from Google ADK.
    
    Returns:
        A dictionary with patient information or error details.
    """
    logger.info(f"Fetching patient info for patient ID: {patient_id}")
    
    try:
        patient = get_patient_by_id(patient_id)
        
        if not patient:
            return {
                "status": "error",
                "error_message": f"Patient with ID {patient_id} not found"
            }
        
        return {
            "status": "success",
            "patient": patient
        }
    
    except Exception as e:
        logger.error(f"Error fetching patient info: {e}")
        return {
            "status": "error",
            "error_message": f"Error fetching patient info: {str(e)}"
        }


def get_medical_data(patient_id: int, tool_context: ToolContext) -> Dict[str, Any]:
    """
    Fetch medical history, medications, and allergies for a patient.
    
    Args:
        patient_id: The ID of the patient.
        tool_context: The tool context from Google ADK.
    
    Returns:
        A dictionary with medical data or error details.
    """
    logger.info(f"Fetching medical data for patient ID: {patient_id}")
    
    try:
        patient = get_patient_by_id(patient_id)
        
        if not patient:
            return {
                "status": "error",
                "error_message": f"Patient with ID {patient_id} not found"
            }
        
        medical_history = get_patient_medical_history(patient_id)
        medications = get_patient_medications(patient_id)
        allergies = get_patient_allergies(patient_id)
        
        return {
            "status": "success",
            "patient": patient,
            "medical_history": medical_history,
            "medications": medications,
            "allergies": allergies
        }
    
    except Exception as e:
        logger.error(f"Error fetching medical data: {e}")
        return {
            "status": "error",
            "error_message": f"Error fetching medical data: {str(e)}"
        }


def get_wound_history(patient_id: int, tool_context: ToolContext) -> Dict[str, Any]:
    """
    Fetch wound records and assessments for a patient.
    
    Args:
        patient_id: The ID of the patient.
        tool_context: The tool context from Google ADK.
    
    Returns:
        A dictionary with wound history or error details.
    """
    logger.info(f"Fetching wound history for patient ID: {patient_id}")
    
    try:
        patient = get_patient_by_id(patient_id)
        
        if not patient:
            return {
                "status": "error",
                "error_message": f"Patient with ID {patient_id} not found"
            }
        
        wound_records = get_patient_wound_records(patient_id)
        
        # Get assessments for each wound
        wounds_with_assessments = []
        for wound in wound_records:
            wound_with_assessments = wound.copy()
            wound_with_assessments["assessments"] = get_wound_assessments(wound["id"])
            wounds_with_assessments.append(wound_with_assessments)
        
        return {
            "status": "success",
            "patient": patient,
            "wound_records": wounds_with_assessments
        }
    
    except Exception as e:
        logger.error(f"Error fetching wound history: {e}")
        return {
            "status": "error",
            "error_message": f"Error fetching wound history: {str(e)}"
        }


def get_all_patient_data(patient_id: int, tool_context: ToolContext) -> Dict[str, Any]:
    """
    Fetch all data for a patient including medical history, medications,
    allergies, and wound records with their assessments.
    
    Args:
        patient_id: The ID of the patient.
        tool_context: The tool context from Google ADK.
    
    Returns:
        A dictionary with all patient data or error details.
    """
    logger.info(f"Fetching all data for patient ID: {patient_id}")
    
    try:
        complete_data = get_complete_patient_data(patient_id)
        
        if not complete_data:
            return {
                "status": "error",
                "error_message": f"Patient with ID {patient_id} not found"
            }
        
        return {
            "status": "success",
            **complete_data
        }
    
    except Exception as e:
        logger.error(f"Error fetching all patient data: {e}")
        return {
            "status": "error",
            "error_message": f"Error fetching all patient data: {str(e)}"
        }
