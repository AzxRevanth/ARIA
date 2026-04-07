from google.adk.agents import Agent

meeting_agent = Agent(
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

    Step 2 - Execute in order:
    - Create a task in Google Tasks for each action item
    - Create a follow-up calendar event if needed
    - Draft a meeting recap email to attendees
   
    Step 3 - Ask the user:
    - Show a full summary of everything extracted
    - Ask: 'Would you like me to save these minutes to Google Docs?'
    - If yes, pass the summary to notes_agent to save as MOM.

    Always be thorough in extraction but concise in output.""",
    sub_agents=[],  # Will be populated after all agents are defined
)