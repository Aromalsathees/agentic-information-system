
import json
from datetime import datetime
from zoneinfo import ZoneInfo

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from .system_prompts import PRIMARY_SUPPORT_AGENT
from django.conf import settings
from .langchain_tools import search_it_jobs, fetch_google_sheet_data


llm = ChatGoogleGenerativeAI(
    model=settings.GEMINI_MODEL,
    api_key=settings.GEMINI_API_KEY,
)

SUPPORT_TOOLS = [
    search_it_jobs,
    fetch_google_sheet_data
]


# Primary Agent
def primary_support_agent(user_message):

    # Get current date and time in India
    current_datetime = datetime.now(
        ZoneInfo("Asia/Kolkata")
    )

    current_date = current_datetime.strftime("%Y-%m-%d")
    current_time = current_datetime.strftime("%H:%M:%S")

    dynamic_prompt = f"""
    CURRENT DATE: {current_date}
    CURRENT TIME: {current_time}
    TIMEZONE: Asia/Kolkata

    IMPORTANT DATE RULES:
    - Always use the above current date.
    - Never assume a different date.
    - Last month means the previous calendar month.
    - This month means the current calendar month.
    - Yesterday means one day before the current date.
    - For monthly revenue, use the exact calendar month.
    - Filter payments using Payment_Date.
    - Never invent financial records.

    {PRIMARY_SUPPORT_AGENT}
    """

    agent = create_agent(
        model=llm,
        tools=SUPPORT_TOOLS,
        system_prompt=dynamic_prompt
    )

    response = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": user_message
            }
        ]
    })

    messages = response["messages"]

    print(messages)

    final_reply = messages[-1].content

    jobs = []

    # Extract tool response
    for msg in messages:

        if getattr(msg, "type", "") == "tool":

            try:
                tool_data = json.loads(msg.content)

                if "jobs" in tool_data:
                    jobs = tool_data["jobs"]

            except (json.JSONDecodeError, TypeError):
                pass

    print("Current date:", current_date)
    print("Final reply:", final_reply)
    print("Here is jobs:", jobs)

    return {
        "reply": final_reply,
        "jobs": jobs
    }









