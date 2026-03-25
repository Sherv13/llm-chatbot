# api/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # HTML UI
    path("", views.IndexView.as_view(), name="index"),

    # REST API
    path("api/conversations/",
         views.ConversationListCreate.as_view(),
         name="conversation-list-create"),

    path("api/conversations/search/",
         views.ConversationSearchView.as_view(),
         name="conversation-search"),

    path("api/conversations/<int:pk>/",
         views.ConversationRetrieveUpdateDestroy.as_view(),
         name="conversation-detail"),

    path("api/conversations/<int:pk>/chat/",
         views.SendMessageView.as_view(),
         name="conversation-chat"),
]
