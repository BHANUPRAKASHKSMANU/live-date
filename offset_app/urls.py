from django.urls import path

from . import views

urlpatterns = [
    path('', views.time_offsets, name='time_offsets'),
    path('snake/', views.snake_game, name='snake_game'),
]
