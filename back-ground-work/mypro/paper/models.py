from django.db import models
from users.models import User
import json

class Paper(models.Model):
	title = models.CharField(max_length=128)
	select_question_num = models.IntegerField(default=0)
	fill_question_num = models.IntegerField(default=0)
	creater = models.CharField(max_length=128)
	is_template = models.BooleanField(default=False)
	template_category = models.CharField(max_length=64, default='', blank=True)
	template_description = models.TextField(default='', blank=True)
	responsible_user = models.CharField(max_length=128, default='', blank=True)
	created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
	updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

class Question_select(models.Model):
	paper = models.ForeignKey(Paper, on_delete=models.CASCADE)
	title = models.CharField(max_length=128)
	option_num = models.IntegerField(default=0)
	mytype = models.CharField(max_length=128)
	order = models.IntegerField(default=0)
	required = models.BooleanField(default=True)
	validation_type = models.CharField(max_length=32, default='none')

class Option(models.Model):
	question = models.ForeignKey(Question_select, on_delete=models.CASCADE)
	text = models.CharField(max_length=128)
	vote_num = models.IntegerField(default=0)
	order = models.IntegerField(default=0)

class Question_fill(models.Model):
	paper = models.ForeignKey(Paper, on_delete=models.CASCADE)
	title = models.CharField(max_length=128)
	order = models.IntegerField(default=0)
	required = models.BooleanField(default=True)
	validation_type = models.CharField(max_length=32, default='none')

class Question_fill_answer(models.Model):
	question = models.ForeignKey(Question_fill, on_delete=models.CASCADE)
	answer = models.CharField(max_length=128)
	author = models.CharField(max_length=128,default='null')
	created_at = models.DateTimeField(auto_now_add=True)

class Option_vote(models.Model):
	option = models.ForeignKey(Option, on_delete=models.CASCADE)
	voter = models.CharField(max_length=128, default='null')
	created_at = models.DateTimeField(auto_now_add=True)

class PaperDraft(models.Model):
	paper_id = models.IntegerField(null=True, blank=True)
	user = models.CharField(max_length=128)
	title = models.CharField(max_length=128, default='未命名问卷')
	questions_data = models.TextField(default='[]')
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def set_questions(self, questions):
		self.questions_data = json.dumps(questions, ensure_ascii=False)

	def get_questions(self):
		try:
			return json.loads(self.questions_data)
		except:
			return []

class UserAnswerHistory(models.Model):
	user = models.CharField(max_length=128)
	question_title = models.CharField(max_length=256)
	question_type = models.CharField(max_length=32)
	answer = models.TextField()
	paper_id = models.IntegerField(null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		indexes = [
			models.Index(fields=['user', 'question_title']),
		]