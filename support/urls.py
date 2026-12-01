from django.urls import path  
from .views import call_agent, home

urlpatterns = [
    path('', home),
    path('call_agent/', call_agent)
]