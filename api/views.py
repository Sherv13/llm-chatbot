# api/views.py
from django.shortcuts import render, get_object_or_404
from django.views import View
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Conversation, Message
from .serializers import (
    ConversationSerializer,
    ConversationListSerializer,
    MessageSerializer,
)
from .gemini_service import get_gemini_response


# ── HTML page views ──────────────────────────────────────────────────────────

class IndexView(View):
    """Renders the single-page chat UI."""
    def get(self, request):
        conversations = Conversation.objects.all()
        return render(request, "api/index.html", {"conversations": conversations})


# ── REST API views ───────────────────────────────────────────────────────────

class ConversationListCreate(generics.ListCreateAPIView):
    """GET /api/conversations/  –  list all conversations.
       POST /api/conversations/ –  create a new one."""
    queryset = Conversation.objects.all()

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ConversationSerializer
        return ConversationListSerializer


class ConversationRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    """GET/PUT/PATCH/DELETE /api/conversations/<pk>/"""
    queryset          = Conversation.objects.all()
    serializer_class  = ConversationSerializer
    lookup_field      = "pk"


class SendMessageView(APIView):
    """
    POST /api/conversations/<pk>/chat/
    Body: { "message": "Hello!" }

    Saves the user message, calls Gemini, saves the reply, returns both.
    """
    def post(self, request, pk):
        conversation = get_object_or_404(Conversation, pk=pk)
        user_text    = request.data.get("message", "").strip()

        if not user_text:
            return Response(
                {"error": "message field is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Build history for Gemini (exclude the new message — it's sent separately)
        history = [
            {"role": msg.role, "parts": [msg.content]}
            for msg in conversation.messages.all()
        ]

        # Call Gemini
        try:
            gemini_reply = get_gemini_response(history, user_text)
        except Exception as exc:
            return Response(
                {"error": f"Gemini API error: {exc}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        # Persist both turns
        user_msg  = Message.objects.create(conversation=conversation, role="user",  content=user_text)
        model_msg = Message.objects.create(conversation=conversation, role="model", content=gemini_reply)

        # Auto-title the conversation after the first exchange
        if conversation.messages.count() == 2:
            first_words = user_text[:60]
            conversation.title = first_words + ("…" if len(user_text) > 60 else "")
            conversation.save()

        return Response(
            {
                "user_message":  MessageSerializer(user_msg).data,
                "model_message": MessageSerializer(model_msg).data,
                "conversation_title": conversation.title,
            },
            status=status.HTTP_201_CREATED,
        )


class ConversationSearchView(APIView):
    """GET /api/conversations/search/?q=keyword"""
    def get(self, request):
        query = request.query_params.get("q", "").strip()
        if query:
            convs = Conversation.objects.filter(title__icontains=query)
        else:
            convs = Conversation.objects.all()
        serializer = ConversationListSerializer(convs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
