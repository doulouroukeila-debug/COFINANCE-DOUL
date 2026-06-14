from django.urls import path
from . import views

urlpatterns = [
    path("", views.NotificationListView.as_view(), name="notification_list"),
    path("unread-count/", views.UnreadCountView.as_view(), name="unread_count"),
    path("<int:pk>/read/", views.MarkAsReadView.as_view(), name="mark_as_read"),
    path("read-all/", views.MarkAsReadView.as_view(), name="mark_all_read"),
]
