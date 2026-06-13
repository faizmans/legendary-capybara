from django.urls import path
from . import views

from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('catalog/', views.product_catalog, name='catalog'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('batch/add/<int:product_id>/', views.add_to_inquiry_batch, name='add_to_batch'),
    path('batch/remove/<int:product_id>/', views.remove_from_batch, name='remove_from_batch'),
    path('review-quote/', views.submit_rfq, name='submit_rfq'),

    path('atelier-workspace/', views.atelier_kanban, name='atelier_kanban'),
    path('atelier-workspace/update/', views.update_inquiry_status, name='update_inquiry_status'),
    path('atelier/', views.atelier_story, name='atelier'),
]