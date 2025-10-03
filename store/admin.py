from django.contrib import admin
from .models import Category, Product

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')           # columns to show in admin list
    prepopulated_fields = {'slug': ('name',)} # auto-fill slug from name

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'created_at')
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ('category',)               # filter sidebar by category
    search_fields = ('name', 'description')   # search bar


