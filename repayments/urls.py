from django.urls import path
from . import views

urlpatterns = [
    path("payments/", views.PaymentListCreateView.as_view(), name="payment_list_create"),
    path("payments/<int:pk>/", views.PaymentDetailView.as_view(), name="payment_detail"),
    path("history/", views.PaymentHistoryView.as_view(), name="payment_history"),
    path("schedules/", views.ScheduleListView.as_view(), name="schedule_list"),
]
