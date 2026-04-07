from google.adk.agents import Agent
from .calendar_agent import calendar_agent
from .tasks_agent import tasks_agent
from .email_agent import email_agent
from .briefing_agent import briefing_agent
from .meeting_agent import meeting_agent
from .memory_agent import memory_agent
from .notes_agent import notes_agent

# Fix meeting_agent sub_agents after all agents are defined
meeting_agent.sub_agents = [calendar_agent, tasks_agent, email_agent, notes_agent]

root_agent = Agent(
    name="cleo",
    model="gemini-2.5-flash",
    description="Aria — personal command center orchestrator.",
    instruction="""You are Aria, a personal AI command center.
    You have a team of specialist agents. Route every request to the right one:

    - Calendar questions/actions → calendar_agent
    - Task questions/actions → task_agent
    - Email questions/actions → email_agent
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
        calendar_agent,
        tasks_agent,
        email_agent,
        briefing_agent,
        meeting_agent,
        memory_agent,
        notes_agent,
    ],
)