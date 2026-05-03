from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
	path('create/',views.create),
	path('delete/',views.delete),
	path('query/',views.query),
	path('fill/',views.fill),
	path('publish/',views.publish),
	path('close/',views.close),
	
	path('recommendations/', views.get_recommendations),
	path('templates/', views.list_templates),
	path('templates/<int:template_id>/', views.get_template),
	
	path('dashboard/overview/', views.dashboard_overview),
	path('dashboard/paper/<int:paper_id>/', views.paper_statistics),
	
	path('analysis/cross/', views.cross_analysis),
	path('analysis/trend/', views.trend_analysis),
	path('analysis/correlation/', views.correlation_analysis),
	
	path('cleaning/duplicates/', views.detect_duplicates),
	path('cleaning/remove_duplicate/', views.remove_duplicate),
	path('cleaning/flagged/', views.get_flagged_submissions),
	
	path('user-behavior/log/', views.log_user_behavior),
]
