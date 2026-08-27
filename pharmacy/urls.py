from django.urls import path
from . import views

urlpatterns = [
    path('inventory/', views.medicine_inventory, name='medicine_inventory'),
    path('inventory/new/', views.medicine_create, name='medicine_create'),
    path('inventory/<int:pk>/edit/', views.medicine_edit, name='medicine_edit'),
    
    # Prescriptions
    path('prescriptions/', views.prescription_list, name='prescription_list'),
    path('prescriptions/new/', views.create_prescription, name='create_prescription'),
    path('prescriptions/new/<int:patient_id>/', views.create_prescription, name='create_prescription_patient'),
    path('prescriptions/<int:pk>/', views.prescription_detail, name='prescription_detail'),
    path('prescriptions/<int:pk>/dispense/', views.dispense_prescription, name='dispense_prescription'),
]
