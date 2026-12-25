from django.urls import path
from .views import (
    blog_detail, blog_list, blog_api, create_comment, create_reply,
    comment_manage, comment_approve, comment_reject, comment_delete,
    comment_reply, block_ip, unblock_ip,
)

urlpatterns = [
    path('api/',blog_api,name='blog_api'),
    path('comment/create/', create_comment, name='create_comment'),
    path('comment/reply/', create_reply, name='create_reply'),  
        # مدیریت کامنت
    path('manage/comments/', comment_manage, name='comment_manage'),
    path('manage/comments/<int:comment_id>/approve/', comment_approve, name='comment_approve'),
    path('manage/comments/<int:comment_id>/reject/', comment_reject, name='comment_reject'),
    path('manage/comments/<int:comment_id>/delete/', comment_delete, name='comment_delete'),
    path('manage/comments/<int:comment_id>/reply/', comment_reply, name='comment_reply'),
    path('manage/block-ip/', block_ip, name='block_ip'),
    path('manage/unblock-ip/', unblock_ip, name='unblock_ip'),

    path('',blog_list,name='blog_list'),
    path('<slug:slug>/',blog_detail,name='blog_detail')
]
