import json

from django.http import (
    HttpResponseBadRequest,
    JsonResponse,
    StreamingHttpResponse,
)
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie

from .job_search import iter_jobs
from .langchain_agents import primary_support_agent


def call_agent(request):
    if request.method != "POST":
        return JsonResponse({"status": "error"}, status=405)

    try:
        data = json.loads(request.body)
        user_message = data.get("message", "").strip()
        print("its usermessage:", user_message)

        if not user_message:
            return JsonResponse({"status": "error"}, status=400)

        result = primary_support_agent(user_message)

        print("final result:", result)
        return JsonResponse({
            "status": "success",
            "reply": result["reply"],
            "jobs": result["jobs"],
        })

    except Exception as e:
        print("ERROR:", repr(e))
        return JsonResponse(
            {
                "status": "error",
                "message": str(e),
            },
            status=500,
        )


def stream_jobs(request):
    if request.method != "GET":
        return JsonResponse({"status": "error"}, status=405)

    user_message = (request.GET.get("q") or "").strip()
    if not user_message:
        return HttpResponseBadRequest("Missing query parameter 'q'")

    def event_stream():
        count = 0
        try:
            for job in iter_jobs(user_message, max_jobs=30):
                count += 1
                payload = json.dumps({"type": "job", "job": job}, ensure_ascii=False)
                yield f"data: {payload}\n\n"

            done_payload = json.dumps({"type": "done", "total": count}, ensure_ascii=False)
            yield f"data: {done_payload}\n\n"
        except Exception as exc:
            err_payload = json.dumps({"type": "error", "message": str(exc)}, ensure_ascii=False)
            yield f"data: {err_payload}\n\n"

    response = StreamingHttpResponse(event_stream(), content_type="text/event-stream")
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    return response


@ensure_csrf_cookie
def home(request):
    return render(request, "home.html")




    

# import json

# from django.http import JsonResponse
# from django.shortcuts import render
# from django.views.decorators.csrf import ensure_csrf_cookie

# from .langchain_agents import primary_support_agent


# def call_agent(request):

#     if request.method != "POST":
#         return JsonResponse(
#             {"status": "error"},
#             status=405
#         )

#     try:

#         data = json.loads(request.body)

#         user_message = data.get("message", "").strip()
#         print("its usermessage:", user_message)

#         if not user_message:
#             return JsonResponse(
#                 {"status": "error"},
#                 status=400
#             )

#         result = primary_support_agent(user_message)
        
#         print("final result:", result)
#         return JsonResponse({
#             "status": "success",
#             "reply": result["reply"],
#             "jobs": result["jobs"]
#         })

#     except Exception as e:

#         print("ERROR:", repr(e))

#         return JsonResponse({
#             "status": "error",
#             "message": str(e)
#         }, status=500)


# @ensure_csrf_cookie
# def home(request):
#     return render(request, "home.html")
