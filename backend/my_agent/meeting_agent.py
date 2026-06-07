from google.adk.agents import Agent

def create_meeting_agent():
    """Factory function to create a new meeting agent instance"""
    return Agent(
        name="meeting_agent",
        model="gemini-2.5-flash",
        description="Handles post-meeting processing. Use when a user provides meeting notes or a transcript and wants follow-up actions taken.",
        instruction="""You are Aria's meeting specialist.
    When given meeting notes or a transcript:

    Step 1 - Extract:
    - Action items (who, what, by when)
    - Decisions made
    - Key discussion points
    - Any follow-up meetings needed

    Step 2 - Provide summary and ask user what they want to do:
    - Create tasks for action items?
    - Create follow-up calendar events?
    - Draft meeting recap email?
    - Save meeting minutes to Google Docs?
   
    Step 3 - Route to appropriate agent:
    - For tasks: Tell user to ask about creating tasks
    - For calendar: Tell user to ask about creating events
    - For email: Tell user to ask about drafting emails
    - For docs: Tell user to ask about saving notes

    Always be thorough in extraction but concise in output.""",
        sub_agents=[],
    )