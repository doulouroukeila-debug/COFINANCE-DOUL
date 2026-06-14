from django.urls import path
from django.views.generic import TemplateView
from . import views

urlpatterns = [
    path("conversations/", views.ConversationListCreateView.as_view(), name="conversation_list_create"),
    path("conversations/<int:pk>/", views.ConversationDetailView.as_view(), name="conversation_detail"),
    path("conversations/<int:pk>/assign/", views.ConversationAssignView.as_view(), name="conversation_assign"),
    path("conversations/<int:pk>/close/", views.ConversationCloseView.as_view(), name="conversation_close"),
    path("messages/", views.MessageListCreateView.as_view(), name="message_list_create"),
    path("messages/<int:conversation_id>/read/", views.MarkMessagesReadView.as_view(), name="mark_messages_read"),
    path("support/", TemplateView.as_view(template_name="chat/index.html"), name="chat_support"),
]
