from django.urls import path
from . import views

urlpatterns = [
    path('session/', views.session_view),
    path('login/', views.login_view),
    path('logout/', views.logout_view),
    path('questions/', views.questions_view),
    path('my-submission/', views.my_submission_view),
    path('submit/', views.submit_view),

    path('admin/login/', views.admin_login_view),
    path('admin/logout/', views.admin_logout_view),
    path('admin/report/', views.admin_report_view),
    path('admin/config/', views.admin_config_view),
    path('admin/save-config/', views.admin_save_config_view),
    path('admin/change-password/', views.admin_change_password_view),

    path('super/login/', views.super_login_view),
    path('super/logout/', views.super_logout_view),
    path('super/list-admins/', views.super_list_admins_view),
    path('super/create-admin/', views.super_create_admin_view),
    path('super/update-admin/', views.super_update_admin_view),
    path('super/delete-admin/', views.super_delete_admin_view),
    path('super/change-password/', views.super_change_password_view),
    path('super/list-users/', views.super_list_users_view),
    path('super/user-submission/', views.super_user_submission_view),
]
