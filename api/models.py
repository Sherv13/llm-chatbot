# api/models.py
from django.db import models


class Conversation(models.Model):
    """A named chat session."""
    title       = models.CharField(max_length=200, default="New Conversation")
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"[{self.id}] {self.title}"


class Message(models.Model):
    """A single turn inside a Conversation."""
    ROLE_CHOICES = [
        ("user",  "User"),
        ("model", "Gemini"),
    ]

    conversation = models.ForeignKey(
        Conversation, on_delete=models.CASCADE, related_name="messages"
    )
    role         = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content      = models.TextField()
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.role.upper()} @ {self.conversation_id}: {self.content[:60]}"
