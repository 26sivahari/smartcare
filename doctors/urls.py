from django.urls import path
from . import views

urlpatterns = [
    # 🚑 STAGE 19: Doctor and Department Recommendation System Routes
    path('recommend/', views.recommendation_form_view, name='recommendation_form_view'),
    path('recommend/suggest/', views.suggest_department_and_doctors, name='suggest_department_and_doctors'),
]
