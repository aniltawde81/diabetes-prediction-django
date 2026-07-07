import pickle
import os
from datetime import datetime

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.http import HttpResponse

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

from .models import Prediction


# 🔥 LOAD MODEL
model_path = os.path.join(os.path.dirname(__file__), "model.pkl")
model = pickle.load(open(model_path, "rb"))


# 🔥 HOME PAGE
@login_required
def home(request):

    result = None
    tip = None
    error = None

    if request.method == "POST":

        preg = float(request.POST['preg'])
        glucose = float(request.POST['glucose'])
        bp = float(request.POST['bp'])
        skin = float(request.POST['skin'])
        insulin = float(request.POST['insulin'])
        bmi = float(request.POST['bmi'])
        dpf = float(request.POST['dpf'])
        age = float(request.POST['age'])

        # 🔥 INPUT VALIDATION

        if glucose < 50 or glucose > 300:
            error = "Glucose level should be between 50 and 300"

        elif bp < 40 or bp > 200:
            error = "Blood Pressure should be between 40 and 200"

        elif skin < 5 or skin > 100:
            error = "Skin Thickness should be between 5 and 100"

        elif insulin < 0 or insulin > 900:
            error = "Insulin should be between 0 and 900"

        elif bmi < 10 or bmi > 70:
            error = "BMI should be between 10 and 70"

        elif dpf < 0 or dpf > 3:
            error = "Diabetes Pedigree should be between 0 and 3"

        elif age < 1 or age > 120:
            error = "Age should be between 1 and 120"

        # ❌ STOP IF INVALID
        if error:
            return render(request, "home.html", {
                "error": error
            })

        # 🔥 PREDICTION
        data = [[preg, glucose, bp, skin, insulin, bmi, dpf, age]]

        prediction = model.predict(data)

        # 🔥 RESULT LOGIC
        if prediction[0] == 1:

            if glucose > 140 or bmi > 30:
                result = "🔴 High Risk of Diabetes"
                tip = "Consult a doctor, maintain diet and exercise daily."

            else:
                result = "🟡 Medium Risk of Diabetes"
                tip = "Control sugar intake and monitor health regularly."

        else:
            result = "🟢 Low Risk of Diabetes"
            tip = "Maintain a healthy lifestyle and regular exercise."

        # 🔥 SAVE HISTORY
        Prediction.objects.create(
            user=request.user,
            glucose=glucose,
            bmi=bmi,
            age=age,
            result=result
        )

        # 🔥 SEND EMAIL
        send_mail(
            'Diabetes Health Report',

            f"""
🏥 DIABETES PREDICTION REPORT

👤 Patient: {request.user.username}
📅 Date: {datetime.now().strftime("%d-%m-%Y %H:%M")}

------------------------------

📊 INPUT DETAILS:
• Glucose Level: {glucose}
• BMI: {bmi}
• Age: {age}

------------------------------

🧠 PREDICTION RESULT:
{result}

------------------------------

💡 HEALTH ADVICE:
{tip}

------------------------------

⚠️ NOTE:
This is an AI-based prediction. Please consult a doctor for medical advice.

Regards,
Smart Diabetes Prediction System
            """,

            'your_email@gmail.com',
            [request.user.email],
            fail_silently=False,
        )

    return render(request, "home.html", {
        "result": result,
        "tip": tip,
        "error": error
    })


# 🔥 SIGNUP
def signup_view(request):

    if request.method == "POST":

        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        # 🔥 CHECK USERNAME EXISTS
        if User.objects.filter(username=username).exists():

            return render(request, "signup.html", {
                "error": "Username already exists"
            })

        # 🔥 CREATE USER
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        user.save()

        return redirect('/login/')

    return render(request, "signup.html")


# 🔥 LOGIN
def login_view(request):

    if request.method == "POST":

        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)
            return redirect('/')

        else:

            return render(request, "login.html", {
                "error": "Invalid username or password"
            })

    return render(request, "login.html")


# 🔥 LOGOUT
def logout_view(request):

    logout(request)
    return redirect('login')


# 🔥 HISTORY PAGE
@login_required
def history_view(request):

    data = Prediction.objects.filter(
        user=request.user
    ).order_by('date')

    # 🔥 GRAPH DATA
    dates = []
    glucose_values = []

    for i in data:
        dates.append(i.date.strftime("%d %b %H:%M"))
        glucose_values.append(i.glucose)

    context = {
        "data": data,
        "dates": dates,
        "glucose": glucose_values
    }

    return render(request, "history.html", context)


# 🔥 DOWNLOAD PDF REPORT
@login_required
def download_report(request):

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="report.pdf"'

    doc = SimpleDocTemplate(response)
    styles = getSampleStyleSheet()

    elements = []

    # 🔥 TITLE
    elements.append(
        Paragraph(
            "<b>Smart Diabetes Prediction Report</b>",
            styles['Title']
        )
    )

    elements.append(Spacer(1, 20))

    # 🔥 USER INFO
    elements.append(
        Paragraph(
            f"Patient: {request.user.username}",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 10))

    # 🔥 GET LATEST DATA
    latest = Prediction.objects.filter(
        user=request.user
    ).last()

    if latest:

        data = [
            ["Parameter", "Value"],
            ["Glucose", latest.glucose],
            ["BMI", latest.bmi],
            ["Age", latest.age],
            ["Result", latest.result],
            ["Date", latest.date.strftime("%d-%m-%Y %H:%M")]
        ]

        table = Table(data)

        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ]))

        elements.append(table)

    elements.append(Spacer(1, 20))

    # 🔥 FOOTER
    elements.append(
        Paragraph(
            "Note: This is an AI-based prediction. Please consult a doctor.",
            styles['Italic']
        )
    )

    doc.build(elements)

    return response