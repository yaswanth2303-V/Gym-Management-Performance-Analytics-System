from django import forms
from .models import Member, Trainer, Workout, MembershipPlan, Payment, Progress


# ---------------- MEMBER ---------------- #
class MemberForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = '__all__'


# ---------------- TRAINER ---------------- #
class TrainerForm(forms.ModelForm):
    class Meta:
        model = Trainer
        fields = '__all__'


# ---------------- WORKOUT ---------------- #
class WorkoutForm(forms.ModelForm):
    class Meta:
        model = Workout
        fields = '__all__'


# ---------------- PLAN ---------------- #
class MembershipPlanForm(forms.ModelForm):
    class Meta:
        model = MembershipPlan
        fields = '__all__'


# ---------------- PAYMENT ---------------- #
class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = [
            'member',
            'amount',
            'payment_method',
            'status', 
        ]
        # ❌ DO NOT include payment_date


# ---------------- PROGRESS ---------------- #
class ProgressForm(forms.ModelForm):
    class Meta:
        model = Progress
        fields = '__all__'