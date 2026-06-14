from django.urls import path
from . import views

urlpatterns = [
    path("products/", views.InsuranceProductListView.as_view(), name="product_list"),
    path("products/create/", views.InsuranceProductCreateView.as_view(), name="product_create"),
    path("products/<int:pk>/", views.InsuranceProductDetailView.as_view(), name="product_detail"),
    path("subscriptions/", views.SubscriptionListCreateView.as_view(), name="subscription_list_create"),
    path("subscriptions/<int:pk>/", views.SubscriptionDetailView.as_view(), name="subscription_detail"),
]
