from django.urls import path
from . import views

urlpatterns = [
    path('', views.risk_form_view, name='risk_form_view'), # 👈 Serves the form page
    path('predict/', views.predict_health_risk, name='predict_health_risk'), # Backend logic
]
