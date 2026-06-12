from django.contrib import admin
from .models import Product, WholesaleTier, BulkInquiry, InquiryItem

class WholesaleTierInline(admin.TabularInline):
    model = WholesaleTier
    extra = 1

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku', 'base_wholesale_price', 'is_featured')
    # Added colors and sizes to the search and detail view
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'sku', 'description', 'image', 'is_featured')
        }),
        ('Manufacturing Specs', {
            'fields': ('available_colors', 'available_sizes', 'base_wholesale_price')
        }),
    )
    inlines = [WholesaleTierInline]

class InquiryItemInline(admin.TabularInline):
    model = InquiryItem
    extra = 0
    readonly_fields = ('product', 'estimated_quantity')
    can_delete = False

@admin.register(BulkInquiry)
class BulkInquiryAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'contact_email', 'business_tax_id', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('company_name', 'contact_email', 'business_tax_id')
    inlines = [InquiryItemInline]

from .models import Product, WholesaleTier, BulkInquiry, InquiryItem, CampaignSlide # Add CampaignSlide to imports

@admin.register(CampaignSlide)
class CampaignSlideAdmin(admin.ModelAdmin):
    list_display = ('title', 'display_order', 'is_active')
    list_editable = ('display_order', 'is_active')