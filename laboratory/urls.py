from django.urls import path
from . import views

urlpatterns = [
    # Dashboard and Catalog Routes
    path('dashboard/', views.lab_staff_dashboard, name='lab_dashboard'),
    path('my-reports/', views.my_lab_reports, name='my_lab_reports'),
    
    # Order / Request Test Map 🔄 (Matches request_lab_test View)
    path('order/', views.request_lab_test, name='request_lab_test'),
    
    # Enter Clinical Results Map 🔄 (Matches enter_lab_result View)
    path('reports/<int:pk>/enter-results/', views.enter_lab_result, name='enter_lab_result'),
]
