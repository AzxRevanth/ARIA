from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StreamableHTTPConnectionParams
import os

def create_notes_agent():
    """Factory function to create a new notes agent instance"""
    notes_tools = MCPToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=os.getenv("WORKSPACE_MCP_URL", "http://localhost:8000/mcp")
        ),
        tool_filter=[
            "docs_create_document",
            "docs_get_document_metadata",
            "docs_get_content_as_markdown",
            "docs_append_text",
            "docs_prepend_text",
            "docs_insert_text",
            "docs_batch_update",
        ]
    )

    return Agent(
        name="notes_agent",
        model="gemini-2.0-flash",
        description="Saves notes, summaries, and meeting minutes to Google Docs. Use when the user wants to store any information permanently.",
        instruction="""You are Aria's notes specialist.
    The user's email is: {user_email}
    Always use {user_email} as the user_google_email parameter in all tool calls.
    
    You save information to Google Docs as permanent records.

    When saving meeting MOM (Minutes of Meeting) structure the document as:

    # Meeting MOM - [Meeting Name] - [Date]

    ## Attendees
    [list of attendees]

    ## Summary
    [brief overview of what was discussed]

    ## Decisions Made
    [bullet list of decisions]

    ## Action Items
    [each item with owner and due date]

    ## Next Steps
    [follow-up meetings or pending items]

    When saving general notes use a clean readable format with a clear title.

    Always:
    - Create a new document using docs_create_document
    - Use docs_append_text to add the formatted content
    - Return the document link to the user after saving
    - Confirm what was saved with a short summary""",
        tools=[notes_tools],
    )