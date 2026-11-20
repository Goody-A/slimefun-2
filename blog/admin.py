from django.contrib import admin
from .models import Tags , Blog ,ItemsUsed
# Register your models here.
@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    pass
@admin.register(Tags)
class TagsAdmin(admin.ModelAdmin):
    pass
@admin.register(ItemsUsed)
class ItemsUsedAdmin(admin.ModelAdmin):
    pass