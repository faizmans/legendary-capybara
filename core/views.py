from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Product, BulkInquiry, InquiryItem, CampaignSlide # <--- ADDED CampaignSlide HERE
from decimal import Decimal

def home(request):
    """Premium landing page displaying full-screen campaign slides."""
    campaigns = CampaignSlide.objects.filter(is_active=True)
    return render(request, 'core/home.html', {'campaigns': campaigns})

def product_catalog(request):
    """Dynamic catalog workspace presenting wholesale pricing configurations."""
    products = Product.objects.all().prefetch_related('tiers')
    return render(request, 'core/catalog.html', {'products': products})

def product_detail(request, product_id):
    """Deep-dive product workspace with technical specs and bulk configuration."""
    product = get_object_or_404(Product.objects.prefetch_related('tiers'), id=product_id)
    
    # Grab 3 random products that are NOT the current product for the "You may also like" section
    related_products = Product.objects.exclude(id=product_id).order_by('?')[:3]
    
    # Split the comma-separated strings into lists for easy HTML rendering
    colors = [c.strip() for c in product.available_colors.split(',')] if product.available_colors else []
    sizes = [s.strip() for s in product.available_sizes.split(',')] if product.available_sizes else []
    
    context = {
        'product': product,
        'colors': colors,
        'sizes': sizes,
        'related_products': related_products
    }
    return render(request, 'core/product_detail.html', context)

def add_to_inquiry_batch(request, product_id):
    """Saves bulk specifications seamlessly directly into session memory."""
    if request.method == 'POST':
        qty = int(request.POST.get('quantity', 50))
        batch = request.session.get('inquiry_batch', {})
        
        # Save or update selected wholesale quantity targets
        batch[str(product_id)] = qty
        request.session['inquiry_batch'] = batch
        messages.success(request, "Collection bundle updated successfully.")
        
    return redirect('catalog')

def remove_from_batch(request, product_id):
    """Drops an item line directly out of the prospective wholesale bundle."""
    batch = request.session.get('inquiry_batch', {})
    if str(product_id) in batch:
        del batch[str(product_id)]
        request.session['inquiry_batch'] = batch
        messages.info(request, "Item removed from prospective batch.")
    return redirect('submit_rfq')

def submit_rfq(request):
    """Finalizes production parameters and logs B2B pipeline entry points."""
    batch = request.session.get('inquiry_batch', {})
    
    if request.method == 'POST':
        company_name = request.POST.get('company_name')
        contact_email = request.POST.get('email')
        business_tax_id = request.POST.get('tax_id', '')
        message = request.POST.get('notes', '')
        
        if not batch:
            messages.error(request, "Your inquiry batch is completely empty.")
            return redirect('catalog')
            
        # Write primary business lead entry point
        inquiry = BulkInquiry.objects.create(
            company_name=company_name,
            contact_email=contact_email,
            business_tax_id=business_tax_id,
            message=message
        )
        
        # Commit item dependencies mapping relative volume counts
        for prod_id, quantity in batch.items():
            product = get_object_or_404(Product, id=int(prod_id))
            InquiryItem.objects.create(inquiry=inquiry, product=product, estimated_quantity=quantity)
            
        # Clean session memory trace
        request.session['inquiry_batch'] = {}
        return render(request, 'core/success.html', {'inquiry': inquiry})
        
    # Process display summaries factoring dynamic discount deductions
    selected_items = []
    grand_total = Decimal('0.00')
    
    for prod_id, qty in batch.items():
        product = get_object_or_404(Product, id=int(prod_id))
        unit_price = product.base_wholesale_price
        
        # Determine the best active tier discount step matched against requested volume
        active_tier = product.tiers.filter(min_quantity__lte=qty).order_by('-min_quantity').first()
        if active_tier:
            discount_multiplier = Decimal(active_tier.discount_percentage) / Decimal('100')
            discount = unit_price * discount_multiplier
            unit_price -= discount
            
        line_total = unit_price * qty
        grand_total += line_total
        
        selected_items.append({
            'product': product,
            'quantity': qty,
            'calculated_unit_price': unit_price,
            'line_total': line_total
        })
        
    context = {
        'selected_items': selected_items,
        'grand_total': grand_total
    }
    return render(request, 'core/rfq_form.html', context)



import json
from django.http import JsonResponse
from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required
def atelier_kanban(request):
    """Internal enterprise dashboard to drag-and-drop B2B pipelines."""
    inquiries = BulkInquiry.objects.all().order_by('-id')
    return render(request, 'core/kanban.html', {'inquiries': inquiries})

@staff_member_required
def update_inquiry_status(request):
    """Hidden API endpoint triggered by Drag & Drop."""
    if request.method == 'POST':
        data = json.loads(request.body)
        inquiry_id = data.get('inquiry_id')
        new_status = data.get('new_status')
        
        inquiry = get_object_or_404(BulkInquiry, id=inquiry_id)
        inquiry.status = new_status
        inquiry.save()
        return JsonResponse({'success': True})
    return JsonResponse({'success': False}, status=400)

def atelier_story(request):
    """Immersive storytelling page for the manufacturing process."""
    return render(request, 'core/atelier.html')