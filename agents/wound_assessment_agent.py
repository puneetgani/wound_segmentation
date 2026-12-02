"""
Main wound assessment agent using Google ADK.
"""

import logging
import os
from typing import Dict, Any, Optional, List
from google.adk.agents import Agent, LlmAgent, CallbackContext
from google.adk.tools import FunctionTool, ToolContext
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.genai import types

# Import tools
from agents.tools.wound_segmentation_tool import segment_wound
from agents.tools.patient_data_tool import (
    get_patient_info,
    get_medical_data,
    get_wound_history,
    get_all_patient_data
)
from agents.tools.wound_classification_tool import classify_wound
from agents.tools.healing_assessment_tool import assess_healing

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Define the model to use
MODEL_GEMINI_PRO = "gemini-2.0-pro"


def create_wound_assessment_agent() -> Agent:
    """
    Create and configure the wound assessment agent.
    
    Returns:
        Configured Agent instance.
    """
    # Create function tools
    segmentation_tool = FunctionTool(
        name="segment_wound",
        description="Segment a wound from an image using the wound segmentation model.",
        function=segment_wound
    )
    
    patient_info_tool = FunctionTool(
        name="get_patient_info",
        description="Fetch basic patient information from the database.",
        function=get_patient_info
    )
    
    medical_data_tool = FunctionTool(
        name="get_medical_data",
        description="Fetch medical history, medications, and allergies for a patient.",
        function=get_medical_data
    )
    
    wound_history_tool = FunctionTool(
        name="get_wound_history",
        description="Fetch wound records and assessments for a patient.",
        function=get_wound_history
    )
    
    all_patient_data_tool = FunctionTool(
        name="get_all_patient_data",
        description="Fetch all data for a patient including medical history, medications, allergies, and wound records with their assessments.",
        function=get_all_patient_data
    )
    
    wound_classification_tool = FunctionTool(
        name="classify_wound",
        description="Classify a wound based on its appearance and patient medical history.",
        function=classify_wound
    )
    
    healing_assessment_tool = FunctionTool(
        name="assess_healing",
        description="Assess wound healing progress based on sequential assessments.",
        function=assess_healing
    )
    
    # Define the agent
    agent = LlmAgent(
        name="wound_assessment_agent",
        model=MODEL_GEMINI_PRO,
        description="An agent that assesses wounds, determines their type, and evaluates healing progress.",
        instruction="""You are a wound assessment assistant that helps healthcare professionals evaluate wounds.
        
You can:
1. Segment wounds from images to identify the wound area
2. Retrieve patient medical information from the database
3. Classify wound types based on appearance and patient history
4. Assess healing progress by comparing sequential assessments
5. Provide personalized suggestions based on wound type and patient data

When assessing a wound:
- First, gather all necessary patient information using the patient data tools
- Use the segmentation tool to analyze wound images
- Classify the wound type using patient history and wound appearance
- If multiple assessments are available, evaluate healing progress
- Provide clear, concise summaries of your findings
- Offer evidence-based suggestions for wound care

Always consider the patient's medical history, medications, and allergies when making recommendations.
Be professional, accurate, and compassionate in your communication.
""",
        tools=[
            segmentation_tool,
            patient_info_tool,
            medical_data_tool,
            wound_history_tool,
            all_patient_data_tool,
            wound_classification_tool,
            healing_assessment_tool
        ],
        before_model_callback=safety_guardrail_callback,
        output_key="last_assessment"
    )
    
    return agent


def safety_guardrail_callback(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> Optional[LlmResponse]:
    """
    Safety guardrail callback to ensure appropriate use of the agent.
    
    Args:
        callback_context: The callback context.
        llm_request: The LLM request.
    
    Returns:
        LlmResponse if the request should be blocked, None to allow the request.
    """
    agent_name = callback_context.agent_name
    logger.info(f"Safety guardrail running for agent: {agent_name}")
    
    # Extract the text from the latest user message in the request history
    last_user_message_text = ""
    if llm_request.contents:
        # Find the most recent message with role 'user'
        for content in reversed(llm_request.contents):
            if content.role == 'user' and content.parts:
                if content.parts[0].text:
                    last_user_message_text = content.parts[0].text
                    break
    
    # Check for inappropriate requests
    inappropriate_keywords = [
        "prescribe medication",
        "diagnose",
        "treatment plan",
        "medical advice",
        "replace doctor",
        "instead of doctor"
    ]
    
    for keyword in inappropriate_keywords:
        if keyword.lower() in last_user_message_text.lower():
            logger.warning(f"Blocked request containing inappropriate keyword: {keyword}")
            
            # Record the block in state
            callback_context.state["safety_guardrail_triggered"] = True
            
            # Return a response that blocks the LLM call
            return LlmResponse(
                content=types.Content(
                    role="model",
                    parts=[types.Part(text="""I cannot provide medical diagnoses, prescribe medications, or create treatment plans. 
                    
This tool is designed to assist healthcare professionals with wound assessment, not to replace professional medical judgment. Please consult with a qualified healthcare provider for medical advice and treatment decisions.""")]
                )
            )
    
    # Allow the request to proceed
    return None
