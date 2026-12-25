from django.contrib import admin
from .models import Tags , Blog ,ItemsUsed , Comment
# Register your models here.
@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    pass
@admin.register(Tags)
class TagsAdmin(admin.ModelAdmin):
    pass
@admin.register(ItemsUsed)
class ItemsUsedAdmin(admin.ModelAdmin):
    list_display = ['blog','item','count','order']
    list_filter = ['blog']
    autocomplete_fields = ['item']

@admin.action(description='تایید کامنت')
def approved_comment(modeladmin, request, queryset):
    queryset.update(is_public=True)
    
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['name','is_public','body','ip_address','created_at']
    list_editable = ['is_public']
    actions = [approved_comment]
