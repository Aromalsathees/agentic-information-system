
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from .langchain_tools import search_kerala_fresher_jobs
from .system_prompts import PRIMARY_SUPPORT_AGENT
from django.conf import settings
from .langchain_tools import search_it_jobs


llm = ChatGoogleGenerativeAI(
    model=settings.GEMINI_MODEL,  
    api_key=settings.GEMINI_API_KEY,
)

SUPPORT_TOOLS = [ search_it_jobs ]


# Primary Agent
def primary_support_agent(user_message):

    agent = create_agent(
        model=llm,
        tools=SUPPORT_TOOLS,
        system_prompt=PRIMARY_SUPPORT_AGENT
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
    print("final reply: ", final_reply)
    print("here is jobs: ", jobs)
    return {
        "reply": final_reply,
        "jobs": jobs
    }
