from django.urls import path
from .views import *

urlpatterns = [
    path('products/', ProductCreateView.as_view()),
    path('', ProductListView.as_view()),
    path('orders/', OrderCreateView.as_view()),
    path('orders/list/', OrderListView.as_view()),
]