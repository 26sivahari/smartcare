from django.urls import path
from . import views

urlpatterns = [
    # 📊 STAGE 20: Hospital Resource Planning Data Science Predictive Routes
    path('predict/', views.resource_prediction_dashboard, name='resource_prediction_dashboard'),
    path('predict/data/', views.calculate_predictive_demand, name='calculate_predictive_demand'),
]
