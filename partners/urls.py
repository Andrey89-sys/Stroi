from django.urls import path
from . import views

urlpatterns = [
    path('', views.partner_list, name='partner_list'),
    path('add/', views.partner_add, name='partner_add'),
    path('edit/<int:pk>/', views.partner_edit, name='partner_edit'),
    path('history/<int:pk>/', views.partner_history, name='partner_history'),
    path('calculate-material/', views.calculate_material_view, name='calculate_material'),
    path('export-csv/', views.export_partners_csv, name='export_partners_csv'),
]