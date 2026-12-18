from django.urls import path
from .views import blog_detail , blog_list , blog_api

urlpatterns = [
    path('api/',blog_api,name='blog_api'),
    path('',blog_list,name='blog_list'),
    path('<slug:slug>/',blog_detail,name='blog_detail')
]
