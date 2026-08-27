from django.urls import path
from . import views

urlpatterns = [
    path('', views.bill_list, name='bill_list'),
    path('new/', views.create_bill, name='create_bill'),
    path('new/<int:patient_id>/', views.create_bill, name='create_bill_patient'),
    path('invoice/<int:pk>/', views.bill_detail, name='bill_detail'),
    path('invoice/<int:pk>/pay/', views.record_payment, name='record_payment'),
]
