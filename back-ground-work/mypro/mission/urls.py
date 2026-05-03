from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
	path('create/', views.create_task),
	path('query/', views.query_tasks),
	path('update_status/', views.update_task_status),
]
