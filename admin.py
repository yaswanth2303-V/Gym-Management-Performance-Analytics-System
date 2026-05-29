from django.contrib import admin
from .models import Trainer, MembershipPlan, Member, Payment, Attendance, Progress, Workout


class TrainerAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'specialization')
    search_fields = ('name',)

class ProgressAdmin(admin.ModelAdmin):
    list_display = ('member', 'date', 'weight', 'bmi', 'body_fat', 'goal')
    list_filter = ('goal', 'date')

# ✅ Workout Admin (NEW)
class WorkoutAdmin(admin.ModelAdmin):
    list_display = ('member', 'date', 'exercise_name', 'category', 'sets', 'reps', 'weight')
    list_filter = ('category', 'date')
    search_fields = ('exercise_name',)


admin.site.register(Trainer)
admin.site.register(MembershipPlan)
admin.site.register(Member)
admin.site.register(Payment)
admin.site.register(Attendance)
admin.site.register(Progress, ProgressAdmin)
admin.site.register(Workout, WorkoutAdmin)