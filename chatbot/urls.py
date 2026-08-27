from django.urls import path
from . import views

urlpatterns = [
    # 🤖 STAGE 21: Hospital Assistant Chatbot Interface Routes
    path('', views.chatbot_dashboard_view, name='chatbot_dashboard_view'),
    path('ask/', views.process_chatbot_message, name='process_chatbot_message'),
]
