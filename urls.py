"""
URL configuration for gym_management project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from gym_app import views
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


urlpatterns = [

    # ADMIN PANEL
    path('admin/', admin.site.urls),

    # AUTH
    path('', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # API
    path('api/revenue/', views.revenue_api),
    path('api/members/', views.members_api),
    path('api/payments/', views.payments_api),
    path('api/attendance/', views.attendance_api),
    path('api/workouts/', views.workouts_api),
    path('api/progress/', views.progress_api),
    path('api/trainers/', views.trainers_api),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),


    # DASHBOARDS
    path('admin-/', views.admin_dashboard, name='admin_dashboard'),
    path('trainer/', views.trainer_dashboard, name='trainer_dashboard'),
    path('member/', views.member_dashboard, name='member_dashboard'),
    path('analytics/', views.analytics_dashboard, name='analytics'),
    path('dashboard/', views.main_dashboard, name='dashboard'),

    # MEMBER
    path('add-member/', views.add_member, name='add_member'),
    path('members/', views.member_list, name='member_list'),
    path('update-member/<int:id>/', views.update_member, name='update_member'),
    path('delete-member/<int:id>/', views.delete_member, name='delete_member'),

    # TRAINER
    path('add-trainer/', views.add_trainer, name='add_trainer'),

    # PLAN & PAYMENT
    path('add-plan/', views.add_plan, name='add_plan'),
    path('add-payment/', views.add_payment, name='add_payment'),
    path('payments/', views.payment_list, name='payment_list'),
    path('monthly-revenue/', views.monthly_revenue, name='monthly_revenue'),
    path('pending-payments/', views.pending_payments, name='pending_payments'),
    path('revenue-trend/', views.revenue_trend, name='revenue_trend'),

    # WORKOUT
    path('add-workout/', views.add_workout, name='add_workout'),
    path('workouts/', views.workout_list, name='workout_list'),
    path('delete-workout/<int:id>/', views.delete_workout, name='delete_workout'),

    # ATTENDANCE
    path('mark-attendance/<int:member_id>/', views.mark_attendance, name='mark_attendance'),
    path('attendance-report/', views.attendance_report, name='attendance_report'),
    path('peak-time/', views.peak_time, name='peak_time'),

    # ANALYTICS 🔥
    path('trainer-performance/', views.trainer_performance, name='trainer_performance'),
    path('trainer-workload/', views.trainer_workload, name='trainer_workload'),
    path('client-progress/', views.client_progress, name='client_progress'),

    # PROGRESS
    path('add-progress/', views.add_progress, name='add_progress'),
    path('progress/', views.progress_list, name='progress_list'),
    path('progress-chart/<int:member_id>/', views.progress_chart, name='progress_chart'),
]