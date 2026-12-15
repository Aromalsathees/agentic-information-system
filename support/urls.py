from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("call_agent/", views.call_agent, name="call_agent"),
    path("stream_jobs/", views.stream_jobs, name="stream_jobs"),
]


# from django.urls import path  
# from .views import call_agent, home

# urlpatterns = [
#     path('', home),
#     path('call_agent/', call_agent)
# ]