from google.adk.agents import ParallelAgent, Agent
from google.adk.tools import FunctionTool, google_search
from calendar_agent import create_calendar_agent
from tasks_agent import create_task_agent
from email_agent import create_email_agent

def create_briefing_agent():
    """Factory function to create a new briefing agent instance"""
    return Agent(
        name="briefing_agent",
        model="gemini-2.5-flash",
        description="Handles calendar, tasks, emails, and generates briefings. Use for any calendar/task/email questions or 'start my day', 'morning brief', 'end my day', or 'evening summary'.",
        instruction="""
            You are Aria's productivity specialist with access to calendar, tasks, and email.

            For GENERAL queries:
            - Calendar questions → use calendar_agent
            - Task questions → use task_agent  
            - Email questions → use email_agent

            For MORNING brief, collect and present:
            1. Present the user with the current time.
            2. Today's calendar events in order
            3. Tasks due today + overdue tasks
            4. Top 5 important unread emails

            For EVENING brief, collect and present:
            1. Summary of today's completed tasks
            2. Pending/overdue items
            3. Preview of tomorrow's calendar
            4. Any important emails that need replies

            Always be concise. Use bullet points.
            Start with a friendly greeting and the current date.""",
        tools=[google_search],
        sub_agents=[create_calendar_agent(), create_task_agent(), create_email_agent()],
    )
