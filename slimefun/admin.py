from django.contrib import admin
from django.db import models
from .models import (
    Category,
    Item,
    Enchantment,
    ItemEnchantment,
    RecipeIngredient,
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

@admin.action(description='فعال کردن صفحه اختصاص')
def enable_page(modeladmin, request, queryset):
    queryset.update(page=True)

@admin.action(description='غیرفعال کردن صفحه اختصاصی')
def disable_page(modeladmin, request, queryset):
    queryset.update(page=False)

@admin.action(description='پاک کردن توضیحات')
def del_desc(modeladmin, request, queryset):
    queryset.update(description=None)

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'persian_name', 'order', 'category', 'is_published']
    list_editable = ['order', 'is_published']
    list_filter = ['category', 'is_published', 'is_electric']
    search_fields = ['name', 'persian_name', 'slug']
    ordering = ['order', 'id']
    readonly_fields = ['slug']
    list_select_related = ['category','created_by']
    actions = [publish, enable_page, disable_page,del_desc]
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




@admin.register(ItemEnchantment)
class ItemEnchantmentAdmin(admin.ModelAdmin):
    list_display = ['item', 'enchantment', 'level']
    list_filter = ['enchantment']
    search_fields = ['item__name', 'enchantment__name']
    autocomplete_fields = ['item', 'enchantment'] 


@admin.register(CraftingRecipe)
class CraftingRecipeAdmin(admin.ModelAdmin):
    list_display = ['result_item', 'station', 'rows', 'columns', 'result_count']
    search_fields = ['result_item', 'station']

@admin.register(RecipeIngredient)
class RecipeIngredientAdmin(admin.ModelAdmin):
    list_display = ['recipe', 'item', 'slot', 'count']
    autocomplete_fields = ['item','recipe'] 