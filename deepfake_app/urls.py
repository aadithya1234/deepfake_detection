from django.urls import path, include
from . import views
from django.contrib.auth import views as auth_views


urlpatterns = [
    # path('', views.upload_image, name='upload_image'),
    path('upload/', views.upload_video, name='upload'),
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('result/', views.result, name='result'),
    path('', views.register, name='register'),

]