# api/urls.py

from django.urls import path
from .views import signup, login, deposit, withdraw, get_balance

urlpatterns = [
    path('signup/', signup, name='signup'),
    path('login/', login, name='login'),
    path('deposit/', deposit, name='deposit'),
    path('withdraw/', withdraw, name='withdraw'),
    path('balance/', get_balance, name='balance'),
]
