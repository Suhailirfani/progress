from django.contrib import admin
from django.urls import  path
from . import views

urlpatterns = [
    path('', views.home_page, name='home_page'),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("progress-card/<int:student_id>/", views.progress_card, name="progress_card"),
    path("upload-users/", views.upload_users, name="upload_users"),
    path("create-user/", views.create_user, name="create_user"),
    path('create_stream/', views.create_stream, name='create_stream'),
    path('create_classroom/', views.create_classroom, name='create_classroom'),
    path("subjects/add/", views.add_subject, name="add_subject"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("marks/add/", views.add_mark, name="add_mark"),
    path("users/delete/<int:user_id>/", views.delete_user, name="delete_user"),
    path('user/list/', views.user_list, name='user_list'),
    path("users/bulk-delete/", views.bulk_delete_users, name="bulk_delete_users"),
    path("users/edit/<int:user_id>/", views.edit_user, name="edit_user"),
    path('students-list/', views.students_list, name='students_list')

]