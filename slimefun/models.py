from django.db import models
from django.utils.text import slugify
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator , MaxValueValidator
from django_ckeditor_5.fields import CKEditor5Field
User = get_user_model()
# Create your models here.

class Category(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    description = models.CharField(max_length=255,blank=True,null=True)
    order = models.PositiveIntegerField(default=0)
    parent = models.ForeignKey('self',blank=True,null=True,on_delete=models.CASCADE,related_name='children')
    icon = models.ImageField(upload_to='media/categories/',blank=True,null=True)
    def __str__(self):
        return self.name
    class Meta:
        ordering = ('order',)

class Enchantment(models.Model):
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(null=True, blank=True)
    max_level = models.PositiveIntegerField(default=5)
    def __str__(self):
        return self.name

       
class Item(models.Model):
    name = models.CharField(max_length=255)
    persian_name = models.CharField(max_length=255,blank=True,null=True)
    description = CKEditor5Field(blank=True,null=True)
    short_description = models.CharField(max_length=500,blank=True,null=True)
    tips = models.CharField(max_length=255,blank=True,null=True)
    slug = models.SlugField(max_length=255,unique=True)
    icon = models.ImageField(upload_to='media/icon/item',blank=True,null=True)
    energy = models.CharField(max_length=55,null=True,blank=True)
    buffer = models.CharField(max_length=55,null=True,blank=True)
    capacity = models.CharField(max_length=55,null=True,blank=True)
    is_electric = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    page = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(to=User,on_delete=models.SET_NULL ,null=True)
    category = models.ForeignKey(to=Category,on_delete=models.SET_NULL,related_name='items' ,null=True,blank=True)
    enchantment = models.ManyToManyField(Enchantment,through='ItemEnchantment',related_name='items')
    order = models.PositiveIntegerField(default=0)
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_tips_list(self):
        if not self.tips:
            return []
        return [t.strip() for t in self.tips.split('-') if t.strip()]
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ('order',)
    
class ItemEnchantment(models.Model):
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    enchantment = models.ForeignKey(Enchantment, on_delete=models.CASCADE)
    level = models.PositiveIntegerField(default=1)
    class Meta:
        unique_together = [['item', 'enchantment']]

    def __str__(self):
        return f"{self.item.name} - {self.enchantment.name} lvl{self.level}"

class CraftingRecipe(models.Model):
    result_item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='recipes')
    station = models.ForeignKey(Item, on_delete=models.SET_NULL, null=True, blank=True, related_name='crafting_recipes')
    result_count = models.PositiveIntegerField(default=1)
    rows = models.PositiveSmallIntegerField(default=3)
    columns = models.PositiveSmallIntegerField(default=3)
    name = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.name or f"Recipe for {self.result_item.name}"

    def get_slots(self):
        slot_map = {ing.slot: ing for ing in self.ingredients.all()}
        total = self.rows * self.columns
        return [slot_map.get(i) for i in range(1, total + 1)]

class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(CraftingRecipe,on_delete=models.CASCADE,related_name='ingredients')
    item = models.ForeignKey(Item,on_delete=models.CASCADE,related_name='recipe_usages')
    slot = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    count = models.PositiveIntegerField(default=1)
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['recipe', 'slot'],
                name='unique_recipe_slot')]