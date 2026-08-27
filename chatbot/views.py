import json
from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt

@login_required
def chatbot_dashboard_view(request):
    """
    Renders the interactive front-end hospital assistant chat workspace interface view.
    """
    return render(request, 'chatbot/chat.html')


@csrf_exempt
def process_chatbot_message(request):
    """
    Hospital Assistant Dialogue Routing Engine.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST method is allowed'}, status=405)

    try:
        body = json.loads(request.body)
        user_message = str(body.get('message', '')).lower().strip()

        # Operational Dialog Keyword Matching Matrix
        if "appointment" in user_message or "book" in user_message or "schedule" in user_message:
            reply = "To book an appointment, navigate to the 'Appointments' tab on your dashboard menu sidebar, click 'Schedule Appointment', select your doctor, and pick an available timeslot."
        
        elif "laboratory" in user_message or "lab" in user_message or "test" in user_message:
            reply = "The laboratory department is located on the ground floor of Block B, right next to the Radiology room. Routine blood sample collection operates from 7:00 AM to 4:00 PM."
        
        elif "hours" in user_message or "visiting" in user_message or "time" in user_message:
            reply = "Standard hospital visiting hours are daily from 10:00 AM to 12:00 PM and from 4:00 PM to 7:00 PM. Only one visitor is permitted per patient bed in the inpatient wards."
        
        elif "report" in user_message or "view" in user_message or "medical records" in user_message:
            reply = "You can view your laboratory and clinical documents securely by logging into your patient portal layout and selecting the 'My Medical Records' or 'Lab Reports' section."
        
        elif "hello" in user_message or "hi" in user_message or "hey" in user_message:
            reply = "Hello! I am your SmartCare Hospital Assistant. How can I help you with our hospital services today?"
            
        else:
            reply = "I can assist you with hospital operations like scheduling appointments, finding the lab, checking visiting hours, or accessing reports. For safety reasons, I cannot provide medical diagnoses, symptom evaluations, or treatment advice."

        return JsonResponse({
            "status": "success",
            "reply": reply,
            "chatbot_nature": "OPERATIONAL INFRASTRUCTURE HELPER ONLY",
            "safety_disclaimer": "Notice: This automated assistant delivers operational guidance only. It is restricted from providing diagnostic reasoning, medication prescribing, or autonomous medical triage advice."
        })

    except Exception as e:
        return JsonResponse({'error': f'Assistant network messaging exception: {str(e)}'}, status=500)
