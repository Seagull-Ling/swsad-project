from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
	path('create/',views.create),
	path('delete/',views.delete),
	path('query/',views.query),
	path('fill/',views.fill),
	path('get_templates/',views.get_templates),
	path('copy_template/',views.copy_template),
	path('save_draft/',views.save_draft),
	path('get_draft/',views.get_draft),
	path('delete_draft/',views.delete_draft),
	path('get_answer_history/',views.get_answer_history),
	path('get_paper_progress/',views.get_paper_progress),
]
