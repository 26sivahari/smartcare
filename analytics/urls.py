from django.urls import path
from . import views

urlpatterns = [
    # Role Dashboards (Stage 14)
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/doctor/', views.doctor_dashboard, name='doctor_dashboard'),
    path('dashboard/patient/', views.patient_dashboard, name='patient_dashboard'),
    path('dashboard/receptionist/', views.receptionist_dashboard, name='receptionist_dashboard'),
    path('dashboard/lab/', views.lab_dashboard, name='lab_dashboard'),
    path('dashboard/pharmacist/', views.pharmacist_dashboard, name='pharmacist_dashboard'),

    # Analytics & AI (Stage 15 & 16)
    path('analytics/', views.analytics_dashboard, name='analytics_dashboard'),
    path('ai-decision-support/', views.ai_decision_support, name='ai_decision_support'),
]
