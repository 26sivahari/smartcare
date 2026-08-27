from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json

# Try to import Doctor model if it exists, otherwise use a placeholder list for safety
try:
    from .models import Doctor
except ImportError:
    Doctor = None

@login_required
def recommendation_form_view(request):
    """
    Renders the interactive symptom matching dashboard layout workspace.
    """
    return render(request, 'doctors/recommend.html')


@csrf_exempt
def suggest_department_and_doctors(request):
    """
    Algorithmic Symptom-to-Department Mapping Engine.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST method is allowed'}, status=405)

    try:
        body = json.loads(request.body)
        symptoms = str(body.get('symptoms', '')).lower().strip()

        # 1. Simple Clinical Keyword Rule Matrix mapping symptoms to departments
        if "chest" in symptoms or "heart" in symptoms or "palpitation" in symptoms:
            recommended_dept = "Cardiology"
        elif "breathing" in symptoms or "cough" in symptoms or "asthma" in symptoms or "lung" in symptoms:
            recommended_dept = "Pulmonology"
        elif "fever" in symptoms or "cold" in symptoms or "flu" in symptoms or "headache" in symptoms:
            recommended_dept = "General Medicine"
        elif "stomach" in symptoms or "vomit" in symptoms or "digestion" in symptoms:
            recommended_dept = "Gastroenterology"
        elif "bone" in symptoms or "fracture" in symptoms or "joint" in symptoms or "knee" in symptoms:
            recommended_dept = "Orthopedics"
        else:
            recommended_dept = "General Medicine"  # Safe default fallback branch

        # 2. Query active doctors registered to that specific department
        available_doctors = []
        if Doctor is not None:
            # Looks up database rows matching the target department text string field
            db_doctors = Doctor.objects.filter(department__iexact=recommended_dept, is_available=True)
            for doc in db_doctors:
                available_doctors.append({
                    "name": doc.name if hasattr(doc, 'name') else f"Dr. {doc.user.get_full_name()}",
                    "specialty": doc.specialization,
                    "schedule": doc.available_timings if hasattr(doc, 'available_timings') else "9:00 AM - 5:00 PM"
                })
        
        # 3. If database query returns empty, provide mock system fallbacks for demonstration presentation
        if not available_doctors:
            available_doctors = [
                {"name": f"Dr. Alex Mercer ({recommended_dept} Lead)", "specialty": recommended_dept, "schedule": "Mon-Fri (09:00 - 17:00)"},
                {"name": f"Dr. Sarah Jenkins", "specialty": "Senior Consultant", "schedule": "Tue-Thu (10:00 - 15:00)"}
            ]

        return JsonResponse({
            "status": "success",
            "recommended_department": recommended_dept,
            "doctors": available_doctors,
            "notice": "Decision Support Only — This mapping assists triage routing and does not replace final clinical direction."
        })

    except Exception as e:
        return JsonResponse({'error': f'Recommendation pipeline breakdown: {str(e)}'}, status=500)
