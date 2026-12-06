from django.urls import path
from . import views
urlpatterns = [
    path('',views.index,name='home'),
    path("api/guide/",views.guide_api,name="guide_api"),
    path("api/search/",views.search_api,name="search_api"),

    path('recipe-builder/', views.recipe_builder, name='recipe_builder'),
    path('api/recipe-builder/search-items/', views.recipe_builder_search_items, name='recipe_builder_search_items'),
    path('api/recipe-builder/get-recipe/', views.recipe_builder_get_recipe, name='recipe_builder_get_recipe'),
    path('api/recipe-builder/save/', views.recipe_builder_save, name='recipe_builder_save'),
    path('api/recipe-builder/list/', views.recipe_builder_list, name='recipe_builder_list'),
    
    path("<slug:slug>/", views.item_detail , name='item_detail'),
    ]
