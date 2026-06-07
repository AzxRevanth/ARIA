from google.adk.agents import Agent
from briefing_agent import create_briefing_agent
from meeting_agent import create_meeting_agent
from memory_agent import memory_agent
from notes_agent import create_notes_agent

def create_root_agent():
    """Factory function to create the root orchestrator agent"""
    return Agent(
        name="cleo",
        model="gemini-2.5-flash",
        description="Aria — personal command center orchestrator.",
        instruction="""You are Aria, a personal AI command center.
    You have a team of specialist agents. Route every request to the right one:

    - Calendar/Task/Email questions → briefing_agent (it has access to calendar, tasks, and email)
    - 'Start my day' / morning brief / evening brief → briefing_agent
    - Meeting notes / transcript processing → meeting_agent
    - Remember this / what did I say about → memory_agent
    - Save notes / create document → notes_agent
    
    If you are unsure, ask user for clarification.
    When asked to summarize/remember something, use memory_agent.

    The user's email is: {user_email}
    
    {user_context}
    
    Always be concise and friendly.
    Never ask for the user's email — it is already known from their session.
    For any destructive action (delete, send) always confirm with the user first.""",
        sub_agents=[
            create_briefing_agent(),
            create_meeting_agent(),
            memory_agent,
            create_notes_agent(),
        ],
    )

# Create the root agent instance
root_agent = create_root_agent()