from django.urls import path
from . import views

urlpatterns = [
    # Keep your existing patient list, detail, and module paths here if they are already present
    path('', views.patient_list, name='patient_list'),
    path('create/', views.patient_create, name='patient_create'),
    path('<int:pk>/', views.patient_detail, name='patient_detail'),
    path('<int:pk>/edit/', views.patient_edit, name='patient_edit'),
    path('<int:pk>/delete/', views.patient_delete, name='patient_delete'),
    
    # EHR & Prescription paths
    path('records/', views.medical_record_list, name='medical_record_list'),
    path('my-records/', views.my_medical_records, name='my_medical_records'),
    path('records/create/', views.medical_record_create, name='medical_record_create'),
    path('records/create/<int:patient_id>/', views.medical_record_create, name='medical_record_create_with_id'),
    path('records/<int:pk>/', views.medical_record_detail, name='medical_record_detail'),
    path('prescription/create/<int:patient_id>/', views.prescription_create, name='prescription_create'),

    # 🚑 STAGE 18: NEW SMART PATIENT TRIAGE ROUTING PATHS
    path('triage/', views.triage_form_view, name='triage_form_view'),
    path('triage/evaluate/', views.evaluate_triage_priority, name='evaluate_triage_priority'),
]
