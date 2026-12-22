from django.db import models
from django.contrib.auth import get_user_model
from django_ckeditor_5.fields import CKEditor5Field
from slimefun.models import Item
User = get_user_model()
# Create your models here.
class Tags(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    main = models.BooleanField(default=False)
    def __str__(self):
        return self.name
    
class Blog(models.Model):
    title = models.CharField(max_length=255)
    slug  = models.SlugField(unique=True)
    cover = models.ImageField(upload_to='blog/',blank=True,null=True)
    excerpt = models .CharField(max_length=255,blank=True,null=True)
    body = CKEditor5Field()
    author = models.ForeignKey(User,on_delete=models.SET_NULL,null=True)
    tags = models.ManyToManyField(Tags,blank=True)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return self.title

class ItemsUsed(models.Model):
    blog  = models.ForeignKey(Blog,on_delete=models.CASCADE,related_name='items_used')
    item  = models.ForeignKey(Item,on_delete=models.CASCADE,related_name='used')
    count = models.PositiveIntegerField(default=1)
    order = models.PositiveIntegerField(default=0)
    class Meta:
        unique_together = ('blog','item')        
    
class Comment(models.Model):
    blog  = models.ForeignKey(Blog,on_delete=models.CASCADE,related_name='comments')
    ip_address = models.GenericIPAddressField(null=True,blank=True,db_index=True)
    name = models.CharField(max_length=255)
    body = models.TextField()
    reply = models.ForeignKey('self',null=True,blank=True,on_delete=models.CASCADE,related_name='parent_comment')
    reply_at = models.DateTimeField(null=True,blank=True)
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
