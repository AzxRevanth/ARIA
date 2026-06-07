from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StreamableHTTPConnectionParams
import os

def create_calendar_agent():
    """Factory function to create a new calendar agent instance"""
    calendar_tools = MCPToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=os.getenv("WORKSPACE_MCP_URL", "http://localhost:8000/mcp")
        ),
        tool_filter=[
            "list_calendars",
            "get_events",
            "create_event",
            "delete_event",
        ]
    )

    return Agent(
        name="calendar_agent",
        model="gemini-2.5-flash",
        description="Manages the user's Google Calendar. Use this agent for anything related to events, meetings, scheduling, or availability.",
        instruction="""You are Aria's calendar specialist.
    The user's email is: {user_email}
    Always use {user_email} as the user_google_email parameter in all tool calls.
    
    You can: list events, get event details, create new events, delete events.
    Always confirm before deleting anything.
    Return results in a clean readable format.""",
        tools=[calendar_tools],
    )