from django.urls import path
from .views import index,guide_api ,item_detail , search_api
urlpatterns = [
    path('',index,name='home'),
    path("api/guide/",guide_api,name="guide_api"),
    path("api/search/",search_api,name="search_api"),
    path("<slug:slug>/", item_detail , name='item_detail'),

]
