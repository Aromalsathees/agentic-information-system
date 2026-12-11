
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie

from .langchain_agents import primary_support_agent


def call_agent(request):

    if request.method != "POST":
        return JsonResponse(
            {"status": "error"},
            status=405
        )

    try:

        data = json.loads(request.body)

        user_message = data.get("message", "").strip()
        print("its usermessage:", user_message)

        if not user_message:
            return JsonResponse(
                {"status": "error"},
                status=400
            )

        result = primary_support_agent(user_message)
        
        print("final result:", result)
        return JsonResponse({
            "status": "success",
            "reply": result["reply"],
            "jobs": result["jobs"]
        })

    except Exception as e:

        print("ERROR:", repr(e))

        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=500)


@ensure_csrf_cookie
def home(request):
    return render(request, "home.html")
