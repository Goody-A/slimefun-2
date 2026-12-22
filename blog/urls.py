from django.urls import path
from .views import blog_detail , blog_list , blog_api , create_comment ,create_reply

urlpatterns = [
    path('api/',blog_api,name='blog_api'),
    path('comment/create/', create_comment, name='create_comment'),
    path('comment/reply/', create_reply, name='create_reply'),  
    path('',blog_list,name='blog_list'),
    path('<slug:slug>/',blog_detail,name='blog_detail')
]
