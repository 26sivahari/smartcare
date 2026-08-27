from django.contrib import admin
from django.urls import path, include
from accounts import views  # ➕ FIXED: Added this import line to stop the NameError crash

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('patients/', include('patients.urls')),
    path('doctors/', include('doctors.urls')),
    path('appointments/', include('appointments.urls')),
    path('laboratory/', include('laboratory.urls')),
    path('pharmacy/', include('pharmacy.urls')),
    path('billing/', include('billing.urls')),
    path('beds/', include('beds.urls')),
    
    # 📊 Central Stage 15 Admin Routing Link Map
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    
    # 🧠 Machine Learning Risk Prediction Pipeline App
    path('predictions/', include('predictions.urls')),  # 👈 paste this line right here
]
