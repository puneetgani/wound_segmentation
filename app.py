"""
Main application entry point for the wound assessment agent.
"""

import os
import logging
import argparse
from typing import Dict, Any, Optional
import google.generativeai as genai
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService, Session
from google.genai.types import Content, Part

# Import configuration
from config import APP_NAME, ADK_CONFIG, PATHS
from agents.wound_assessment_agent import create_wound_assessment_agent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def setup_google_api():
    """Set up the Google API with the API key."""
    api_key = ADK_CONFIG.get("api_key")
    if not api_key:
        raise ValueError("Google API key is not set. Please set it in config.py or as an environment variable.")
    
    genai.configure(api_key=api_key)
    logger.info("Google API configured successfully")


def initialize_agent() -> Runner:
    """
    Initialize the wound assessment agent and runner.
    
    Returns:
        Runner instance for the agent.
    """
    # Create the agent
    agent = create_wound_assessment_agent()
    logger.info(f"Created agent: {agent.name}")
    
    # Create session service
    session_service = InMemorySessionService()
    
    # Create runner
    runner = Runner(
        agent=agent,
        app_name=APP_NAME,
        session_service=session_service
    )
    logger.info(f"Created runner for agent: {agent.name}")
    
    return runner


def run_interactive_session(runner: Runner):
    """
    Run an interactive session with the wound assessment agent.
    
    Args:
        runner: The agent runner.
    """
    user_id = "interactive_user"
    session_id = "interactive_session"
    
    print("\n=== Wound Assessment Agent ===")
    print("Type 'exit' to end the session.")
    print("Example commands:")
    print("- 'Assess the wound for patient 1'")
    print("- 'Segment the wound in image /path/to/image.jpg'")
    print("- 'Classify the wound type for patient 2 with image /path/to/image.jpg'")
    print("- 'Check healing progress for patient 3's wound'\n")
    
    while True:
        # Get user input
        user_input = input("\nYou: ")
        
        # Check if user wants to exit
        if user_input.lower() in ["exit", "quit", "bye"]:
            print("\nThank you for using the Wound Assessment Agent. Goodbye!")
            break
        
        # Create user message
        user_message = Content(parts=[Part(text=user_input)])
        
        # Run the agent
        print("\nAgent: ", end="")
        response_text = ""
        
        for event in runner.run(
            user_id=user_id,
            session_id=session_id,
            new_message=user_message
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            response_text += part.text
                            print(part.text)
        
        # Check if there are any artifacts to display
        session = runner.session_service.get_session(APP_NAME, user_id, session_id)
        if session and session.artifacts:
            print("\nArtifacts:")
            for name, path in session.artifacts.items():
                print(f"- {name}: {path}")


def main():
    """Main entry point for the application."""
    try:
        # Set up Google API
        setup_google_api()
        
        # Initialize agent
        runner = initialize_agent()
        
        # Run interactive session
        run_interactive_session(runner)
    
    except Exception as e:
        logger.error(f"Error running application: {e}")
        print(f"\nError: {e}")


if __name__ == "__main__":
    main()
