from django.db import models
from django.contrib.auth.models import User

class ChatMessage(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    session_id = models.CharField(max_length=100, default='anonymous')
    user_message = models.TextField()
    bot_response = models.TextField()
    detected_intent = models.CharField(max_length=50, default='general_faq')
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Chat [{self.detected_intent}] {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
