from django.contrib.auth.models import AbstractUser
from datetime import date
from django.db import models
from django.conf import settings


# ---------------- USER ---------------- #
class User(AbstractUser):

    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('trainer', 'Trainer'),
        ('member', 'Member'),
    ]

    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    def __str__(self):
        return self.username


# ---------------- TRAINER ---------------- #
class Trainer(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    specialization = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# ---------------- MEMBERSHIP PLAN ---------------- #
class MembershipPlan(models.Model):
    plan_name = models.CharField(max_length=50)
    duration_months = models.IntegerField()
    price = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return self.plan_name


# ---------------- MEMBER ---------------- #

class Member(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=10,
        choices=[('Active', 'Active'), ('Inactive', 'Inactive')],
        default='Active'
    )

    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    email = models.EmailField()

    join_date = models.DateField(default=date.today)

    trainer = models.ForeignKey(
        'Trainer',
        on_delete=models.SET_NULL,
        null=True,
        related_name="members"
    )

    plan = models.ForeignKey(
        'MembershipPlan',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    height = models.FloatField(null=True, blank=True)  # in meters
    weight = models.FloatField(null=True, blank=True)  # in kg
    bmi = models.FloatField(null=True, blank=True)

    # ✅ AUTO BMI CALCULATION
    def save(self, *args, **kwargs):
        if self.height and self.weight and self.height > 0:
            self.bmi = round(self.weight / (self.height ** 2), 2)
        else:
            self.bmi = None
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# ---------------- PAYMENT ---------------- #
class Payment(models.Model):
    STATUS_CHOICES = [
        ('Paid', 'Paid'),
        ('Pending', 'Pending'),
    ]

    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    payment_date = models.DateField(auto_now_add=True)
    payment_method = models.CharField(max_length=50)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"{self.member.name} - {self.amount} - {self.status}"


# ---------------- ATTENDANCE ---------------- #
class Attendance(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="attendance")

    date = models.DateField(auto_now_add=True)
    check_in_time = models.TimeField(auto_now_add=True)

    status = models.CharField(
        max_length=10,
        choices=[('Present', 'Present'), ('Absent', 'Absent')],
        default='Present'
    )

    def __str__(self):
        return f"{self.member.name} - {self.date}"


# ---------------- WORKOUT ---------------- #
class Workout(models.Model):

    CATEGORY_CHOICES = (
        ('chest', 'Chest'),
        ('back', 'Back'),
        ('legs', 'Legs'),
        ('biceps', 'Biceps'),
        ('triceps', 'Triceps'),
        ('shoulders', 'Shoulders'),
    )

    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="workouts")

    date = models.DateField(auto_now_add=True)

    exercise_name = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)

    sets = models.IntegerField()
    reps = models.IntegerField()
    weight = models.FloatField()

    def __str__(self):
        return f"{self.member.name} - {self.exercise_name}"


# ---------------- PROGRESS ---------------- #
class Progress(models.Model):

    GOAL_CHOICES = [
        ('fat_loss', 'Fat Loss'),
        ('lean_bulk', 'Lean Bulk'),
        ('maintenance', 'Maintenance'),
    ]

    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="progress")

    date = models.DateField(auto_now_add=True)

    weight = models.FloatField()
    height = models.FloatField(null=True, blank=True)

    bmi = models.FloatField(null=True, blank=True)
    body_fat = models.FloatField(null=True, blank=True)

    goal = models.CharField(max_length=20, choices=GOAL_CHOICES, default='maintenance')

    notes = models.TextField(blank=True, null=True)

    
    # ✅ CORRECT PLACE
    def bmi_category(self):
        if self.bmi:
            if self.bmi < 18.5:
                return "Underweight"
            elif self.bmi < 25:
                return "Normal"
            elif self.bmi < 30:
                return "Overweight"
            else:
                return "Obese"
        return "N/A"
    
   



# ---------------- TRAINER WORKLOAD ---------------- #
class TrainerWorkload(models.Model):
    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE, related_name="workload")

    total_members = models.IntegerField()
    sessions_per_day = models.IntegerField()

    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.trainer.name