from django.contrib import admin
from django.db import models
from .models import (
    Category,
    Item,
    Enchantment,
    CraftingStation,
    ItemEnchantment,
    CraftingRecipe,
)


@admin.action(description='publish')
def publish(modeladmin,request,queryset):
    queryset.update(is_published=True)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'order', 'parent', 'slug']
    list_editable = ['order']      
    list_filter = ['parent']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)} 


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'persian_name', 'order', 'category', 'is_published']
    list_editable = ['order', 'is_published']
    list_filter = ['category', 'is_published', 'is_electric']
    search_fields = ['name', 'persian_name', 'slug']
    ordering = ['order', 'id']
    readonly_fields = ['slug']
    list_select_related = ['category','created_by']
    actions=[publish]
    def get_exclude(self, request, obj=None):
        return ['created_by']
    
    def save_model(self,request,obj,form,change):
        if not change:
            obj.created_by = request.user
            last_order = Item.objects.filter(category = obj.category).aggregate(max_order = models.Max('order'))['max_order']
            obj.order = (last_order or 0)+1
        super().save_model(request,obj,form,change)


@admin.register(Enchantment)
class EnchantmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'max_level']
    search_fields = ['name']


@admin.register(CraftingStation)
class CraftingStationAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


@admin.register(ItemEnchantment)
class ItemEnchantmentAdmin(admin.ModelAdmin):
    list_display = ['item', 'enchantment', 'level']
    list_filter = ['enchantment']
    search_fields = ['item__name', 'enchantment__name']
    autocomplete_fields = ['item', 'enchantment'] 


@admin.register(CraftingRecipe)
class CraftingRecipeAdmin(admin.ModelAdmin):
    list_display = ['result_item', 'ingredient', 'slot', 'count', 'is_slimefun']
    list_filter = ['is_slimefun']
    search_fields = ['result_item__name', 'ingredient__name']
    autocomplete_fields = ['result_item', 'ingredient']