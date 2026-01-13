from django.urls import path
from api import views

urlpatterns = [
    path('home/<str:group>/', views.index, name='index'),
]
