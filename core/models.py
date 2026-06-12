from django.db import models

class Product(models.Model):
    name = models.CharField(max_length=255)
    sku = models.CharField(max_length=50, unique=True)
    description = models.TextField()
    base_wholesale_price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products/') 
    available_colors = models.CharField(max_length=255, blank=True, help_text="e.g., Obsidian Black, Arctic White, Raw Linen")
    available_sizes = models.CharField(max_length=255, blank=True, help_text="e.g., XS, S, M, L, XL, XXL")
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class WholesaleTier(models.Model):
    """Dynamic pricing tiers per product (e.g., 50-100 units = 10% off)"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='tiers')
    min_quantity = models.IntegerField()
    discount_percentage = models.IntegerField(help_text="Enter percentage e.g., 15 for 15%")

    def __str__(self):
        return f"{self.product.name} - Min: {self.min_quantity} (-{self.discount_percentage}%)"

class BulkInquiry(models.Model):
    STATUS_CHOICES = [
        ('new', 'New Inquiries'),
        ('quoted', 'Quoted'),
        ('production', 'In Production'),
        ('shipped', 'Shipped'),
    ]
    company_name = models.CharField(max_length=255)
    contact_email = models.EmailField()
    business_tax_id = models.CharField(max_length=100, blank=True, help_text="Optional Business Verification")
    message = models.TextField(help_text="Details about customization, branding, or logistics")


    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Inquiry from {self.company_name}"

class InquiryItem(models.Model):
    inquiry = models.ForeignKey(BulkInquiry, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    estimated_quantity = models.IntegerField()


class CampaignSlide(models.Model):
    title = models.CharField(max_length=255, help_text="e.g., Summer Archive, Core Collection")
    kicker = models.CharField(max_length=100, blank=True, help_text="e.g., Volume 01")
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='campaigns/', help_text="Upload high-res landscape or portrait model shots")
    button_text = models.CharField(max_length=50, default="View Collection")
    link_url = models.CharField(max_length=255, default="/catalog/")
    display_order = models.IntegerField(default=0, help_text="Lowest number shows first")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order']

    def __str__(self):
        return self.title