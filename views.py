from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from datetime import date
from gym_app.forms import MemberForm, TrainerForm, WorkoutForm, MembershipPlanForm, PaymentForm, ProgressForm
from django.views.decorators.http import require_POST
from django.contrib.auth import get_user_model
from django.db.models.functions import ExtractMonth, ExtractHour
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from gym_app.models import Member, Payment, Attendance, Workout, Progress, Trainer, MembershipPlan
import json
User = get_user_model()

# ---------------- AUTH ---------------- #

def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            if user.role == "admin":
                return redirect("admin_dashboard")

            elif user.role == "trainer":
                if hasattr(user, 'trainer'):
                    return redirect("trainer_dashboard")
                return render(request, "login.html", {"error": "Trainer profile not created"})

            elif user.role == "member":
                if hasattr(user, 'member'):
                    return redirect("member_dashboard")
                return render(request, "login.html", {"error": "Member profile not created"})

        return render(request, "login.html", {"error": "Invalid username or password"})

    return render(request, "login.html")


def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        role = request.POST.get("role")
        admin_code = request.POST.get("admin_code")

        if User.objects.filter(username=username).exists():
            return render(request, "register.html", {"error": "Username already exists"})

        if role == "admin" and admin_code != "1234":
            return render(request, "register.html", {"error": "Invalid admin code"})

        user = User.objects.create_user(username=username, password=password, role=role)

        # Ensure at least one plan exists
        plan = MembershipPlan.objects.first()

        if role == "member":
            Member.objects.create(
                user=user,
                name=username,
                phone="0000000000",
                email="temp@gmail.com",
                plan=plan
            )

        elif role == "trainer":
            Trainer.objects.create(
                user=user,
                name=username,
                phone="",
                specialization=""
            )

        return redirect("login")

    return render(request, "register.html")


@login_required
def logout_view(request):
    logout(request)
    return redirect("login")



# ----------------REVENUE API ---------------- #
@api_view(['GET'])

def revenue_api(request):
    data = Payment.objects.values('payment_date', 'amount')
    return Response(list(data))

# ---------------- MEMBERS API ---------------- #
@api_view(['GET'])

def members_api(request):
    data = Member.objects.values(
        'id', 'name', 'status', 'join_date', 'trainer_id'
    )
    return Response(list(data))


# ---------------- PAYMENTS API ---------------- #
@api_view(['GET'])

def payments_api(request):
    data = Payment.objects.values(
        'id', 'member_id', 'amount', 'payment_date', 'status'
    )
    return Response(list(data))


# ---------------- ATTENDANCE API ---------------- #
@api_view(['GET'])

def attendance_api(request):
    data = Attendance.objects.values(
        'id', 'member_id', 'date', 'check_in_time', 'status'
    )
    return Response(list(data))


# ---------------- WORKOUT API ---------------- #
@api_view(['GET'])

def workouts_api(request):
    data = Workout.objects.values(
        'id', 'member_id', 'exercise_name', 'category', 'sets', 'reps', 'weight', 'date'
    )
    return Response(list(data))


# ---------------- PROGRESS API ---------------- #
@api_view(['GET'])

def progress_api(request):
    data = Progress.objects.values(
        'id', 'member_id', 'weight', 'bmi', 'body_fat', 'date', 'goal'
    )
    return Response(list(data))


# ---------------- TRAINER API ---------------- #
@api_view(['GET'])

def trainers_api(request):
    data = Trainer.objects.values(
        'id', 'name', 'specialization'
    )
    return Response(list(data))


# ---------------- DASHBOARDS ---------------- #

@login_required
def admin_dashboard(request):
    if request.user.role != "admin":
        return redirect("login")

    context = {
        'members_count': Member.objects.count(),
        'trainers_count': Trainer.objects.count(),
        'payments_count': Payment.objects.count(),
        'attendance_count': Attendance.objects.count(),
    }

    return render(request, "admin_dashboard.html", context)



@login_required
def trainer_dashboard(request):
    if request.user.role != "trainer":
        return redirect("login")

    trainer = request.user.trainer
    members = Member.objects.filter(trainer=trainer)

    today = date.today()

    # ONLY trainer members attendance
    today_attendance = Attendance.objects.filter(
        member__in=members,
        date=today
    )

    attended_today = list(
        today_attendance.values_list('member_id', flat=True)
    )

    context = {
        "members": members,
        "active_members": members.filter(status="Active").count(),
        "sessions_today": today_attendance.count(),
        "attended_today": attended_today,
        "workouts": Workout.objects.filter(member__in=members)[:5],
        "progress": Progress.objects.filter(member__in=members)[:5],
    }

    return render(request, "trainer_dashboard.html", context)


@login_required
def member_dashboard(request):
    if request.user.role != "member":
        return redirect("login")

    member = request.user.member

    workouts = Workout.objects.filter(member=member).order_by('-date')[:5]
    progress = Progress.objects.filter(member=member).order_by('-date')[:5]

    context = {
        "member": member,
        "workouts": workouts,
        "progress": progress,
        "attendance_count": Attendance.objects.filter(member=member).count(),
        "workout_count": Workout.objects.filter(member=member).count(),
    }

    return render(request, "member_dashboard.html", context)



def analytics_dashboard(request):

    # KPI
    total_members = Member.objects.count()
    active_members = Member.objects.filter(status='Active').count()
    total_revenue = Payment.objects.aggregate(Sum('amount'))['amount__sum'] or 0

    avg_attendance = (
        Attendance.objects.count() / total_members
        if total_members > 0 else 0
    )

    # MEMBER GROWTH
    member_growth = list(
        Member.objects
        .annotate(month=ExtractMonth('join_date'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )

    # REVENUE TREND
    revenue = list(
        Payment.objects
        .annotate(month=ExtractMonth('payment_date'))
        .values('month')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )
    # ✅ FIX DECIMAL → FLOAT
    for r in revenue:
     r['total'] = float(r['total'] or 0)

    # PEAK HOURS (FIXED NULL ISSUE)
    peak = list(
        Attendance.objects
        .exclude(check_in_time__isnull=True)
        .annotate(hour=ExtractHour('check_in_time'))
        .values('hour')
        .annotate(count=Count('id'))
        .order_by('hour')
    )

    # WORKOUT POPULARITY
    workouts = list(
        Workout.objects
        .values('category')
        .annotate(count=Count('id'))
    )

    # TRAINER PERFORMANCE (SAFE VERSION)
    trainers = list(
        Trainer.objects
        .annotate(total_members=Count('members'))  # safer
        .values('name', 'total_members')
    )

    return render(request, 'analytics_dashboard.html', {
        'total_members': total_members,
        'active_members': active_members,
        'total_revenue': total_revenue,
        'avg_attendance': round(avg_attendance, 2),

        # ✅ SEND SAFE JSON
        'member_growth': json.dumps(member_growth),
        'revenue': json.dumps(revenue),
        'peak': json.dumps(peak),
        'workouts': json.dumps(workouts),
        'trainers': json.dumps(trainers),
    })


def main_dashboard(request):

    # COUNTS
    members = Member.objects.count()
    trainers = Trainer.objects.count()
    payments = Payment.objects.count()
    attendance = Attendance.objects.count()

    # REVENUE
    total_revenue = Payment.objects.aggregate(Sum('amount'))['amount__sum'] or 0

    # MEMBER GROWTH
    member_growth = list(
        Member.objects
        .values('join_date__month')
        .annotate(count=Count('id'))
    )

    # REVENUE GROWTH (FIX DECIMAL 🚨)
    revenue_growth = list(
        Payment.objects
        .values('payment_date__month')
        .annotate(total=Sum('amount'))
    )

    revenue_growth = [
        {
            "payment_date__month": x["payment_date__month"],
            "total": float(x["total"]) if x["total"] else 0
        }
        for x in revenue_growth
    ]

    # WORKOUT DATA
    workout_data = list(
        Workout.objects
        .values('category')
        .annotate(count=Count('id'))
    )

    # PEAK HOURS
    peak_hours = list(
        Attendance.objects
        .values('check_in_time__hour')
        .annotate(count=Count('id'))
    )

    context = {
        'members': members,
        'trainers': trainers,
        'payments': payments,
        'attendance': attendance,
        'total_revenue': float(total_revenue),  # ✅ FIX

        # ✅ CONVERT TO JSON STRINGS
        'member_growth': json.dumps(member_growth),
        'revenue_growth': json.dumps(revenue_growth),
        'workout_data': json.dumps(workout_data),
        'peak_hours': json.dumps(peak_hours),
    }

    return render(request, 'main_dashboard.html', context)
# ---------------- MEMBER ---------------- #

@login_required
def add_member(request):
    form = MemberForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('member_list')

    return render(request, 'add_member.html', {'form': form})


@login_required
def member_list(request):
    return render(request, 'member_list.html', {'members': Member.objects.all()})


@login_required
def update_member(request, id):
    member = get_object_or_404(Member, id=id)
    form = MemberForm(request.POST or None, instance=member)

    if form.is_valid():
        form.save()
        return redirect('member_list')

    return render(request, 'add_member.html', {'form': form})


@login_required
def delete_member(request, id):
    member = get_object_or_404(Member, id=id)

    if request.method == "POST":
        member.delete()

    return redirect('member_list')


# ---------------- TRAINER ---------------- #

@login_required
def add_trainer(request):
    form = TrainerForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('dashboard')

    return render(request, 'add_trainer.html', {'form': form})


@login_required
def trainer_performance(request):
    trainers = Trainer.objects.annotate(
        total_members=Count('members')   # FIXED
    )
    return render(request, "trainer_performance.html", {"trainers": trainers})


@login_required
def trainer_workload(request):
    trainers = Trainer.objects.annotate(
        total_members=Count('members')   # FIXED
    )

    for t in trainers:
        t.status = "Overloaded" if t.total_members > 10 else "Normal"

    labels = [t.name for t in trainers]
    data = [t.total_members for t in trainers]

    return render(request, "trainer_workload.html", {
        "trainers": trainers,
        "labels": labels,
        "data": data
    })


# ---------------- PAYMENT ---------------- #

@login_required
def add_payment(request):
    form = PaymentForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('payment_list')

    return render(request, 'add_payment.html', {'form': form})


@login_required
def payment_list(request):
    return render(request, 'payment_list.html', {'payments': Payment.objects.all()})

@login_required
def monthly_revenue(request):

    revenue = (
        Payment.objects
        .annotate(month=ExtractMonth('payment_date'))
        .values('month')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )

    return render(request, 'monthly_revenue.html', {'revenue': revenue})

@login_required
def pending_payments(request):
    pending = Payment.objects.filter(status='Pending')
    return render(request, 'pending_payment.html', {'pending': pending})


@login_required
def revenue_trend(request):
    data = (
        Payment.objects
        .annotate(month=ExtractMonth('payment_date'))
        .values('month')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )

    months = [f"Month {x['month']}" for x in data]
    totals = [x['total'] for x in data]

    return render(request, 'revenue_trend.html', {
        'months': months,
        'totals': totals
    })

@login_required
def add_plan(request):
    form = MembershipPlanForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect('dashboard')

    return render(request, 'add_plan.html', {'form': form})


# ---------------- ATTENDANCE ---------------- #

@login_required
@require_POST
def mark_attendance(request, member_id):
    member = get_object_or_404(Member, id=member_id)

    today = date.today()

    if not Attendance.objects.filter(member=member, date=today).exists():
        Attendance.objects.create(member=member)

    return redirect('trainer_dashboard')

@login_required
def attendance_report(request):
    members = Member.objects.all()
    data = []

    for m in members:
        total_days = 30
        present_days = Attendance.objects.filter(member=m).count()

        percentage = (present_days / total_days) * 100 if total_days > 0 else 0

        data.append({
            'name': m.name,
            'percentage': round(percentage, 2)
        })

    return render(request, 'attendance_report.html', {'data': data})

@login_required
def peak_time(request):
    peak = (
        Attendance.objects
        .values('check_in_time')
        .annotate(count=Count('id'))
        .order_by('-count')[:5]
    )

    return render(request, 'peakgym_time.html', {'peak': peak})




# ---------------- PROGRESS ---------------- #

@login_required
def add_progress(request):
    form = ProgressForm(request.POST or None)

    if form.is_valid():
        progress = form.save(commit=False)

        # attach logged-in member automatically
        if request.user.role == "member":
            progress.member = request.user.member

        progress.save()
        return redirect('progress_list')

    return render(request, 'add_progress.html', {'form': form})


@login_required
def progress_list(request):
    if request.user.role == "member":
        data = Progress.objects.filter(member=request.user.member)
    else:
        data = Progress.objects.all()

    return render(request, 'progress_list.html', {'data': data})


@login_required
def progress_chart(request, member_id):

    # SECURITY FIX 🔒
    if request.user.role == "member":
        if request.user.member.id != int(member_id):
            return redirect("member_dashboard")

    records = Progress.objects.filter(
        member_id=member_id
    ).order_by('date')

    dates = [r.date.strftime("%d %b") for r in records]
    weights = [r.weight for r in records]

    current_weight = weights[-1] if weights else None
    first_weight = weights[0] if weights else None

    weight_change = (current_weight - first_weight) if weights else None
    latest_bmi = records.last().bmi if records.exists() else None

    return render(request, "progress_chart.html", {
        "dates": json.dumps(dates),
        "weights": json.dumps(weights),
        "current_weight": current_weight,
        "weight_change": weight_change,
        "latest_bmi": latest_bmi,
    })

@login_required
def client_progress(request):
    return render(request, "client_progress.html", {
        "members": Member.objects.all()
    })

# ---------------- WORKOUT ---------------- #

@login_required
def add_workout(request):
    form = WorkoutForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect('workout_list')

    return render(request, 'add_workout.html', {'form': form})

@login_required
def workout_list(request):
    workouts = Workout.objects.all()
    return render(request, 'workout_list.html', {'workouts': workouts})

@login_required
def delete_workout(request, id):
    workout = get_object_or_404(Workout, id=id)

    if request.method == "POST":
        workout.delete()

    return redirect('workout_list')