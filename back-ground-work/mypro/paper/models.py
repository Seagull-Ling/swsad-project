from django.db import models
from django.utils import timezone
from users.models import User

PAPER_STATUS = (
    ('draft', '草稿'),
    ('published', '已发布'),
    ('closed', '已关闭'),
)

PAPER_CATEGORY = (
    ('survey', '调查问卷'),
    ('feedback', '反馈问卷'),
    ('test', '测试问卷'),
    ('vote', '投票问卷'),
    ('other', '其他'),
)

QUESTION_TYPES = (
    ('single', '单选题'),
    ('multiple', '多选题'),
    ('rating', '评分题'),
    ('fill', '填空题'),
)

class Paper(models.Model):
	title = models.CharField(max_length=128)
	select_question_num = models.IntegerField(default=0)
	fill_question_num = models.IntegerField(default=0)
	creater = models.CharField(max_length=128)
	category = models.CharField(max_length=32, choices=PAPER_CATEGORY, default='survey')
	tags = models.CharField(max_length=256, blank=True, null=True)
	status = models.CharField(max_length=32, choices=PAPER_STATUS, default='draft')
	description = models.TextField(blank=True, null=True)
	created_at = models.DateTimeField(default=timezone.now)
	updated_at = models.DateTimeField(auto_now=True)
	deadline = models.DateTimeField(blank=True, null=True)
	
	def __str__(self):
		return self.title
	
	def get_tags_list(self):
		if self.tags:
			return [tag.strip() for tag in self.tags.split(',')]
		return []
	
	def get_total_responses(self):
		return PaperSubmission.objects.filter(paper=self).count()


class Question_select(models.Model):
	paper = models.ForeignKey(Paper, on_delete=models.CASCADE, related_name='select_questions')
	title = models.CharField(max_length=128)
	option_num = models.IntegerField(default=0)
	mytype = models.CharField(max_length=128, default='single')
	question_type = models.CharField(max_length=32, choices=QUESTION_TYPES, default='single')
	order = models.IntegerField(default=0)
	is_required = models.BooleanField(default=True)
	max_rating = models.IntegerField(default=5, null=True, blank=True)
	
	def __str__(self):
		return self.title


class Option(models.Model):
	question = models.ForeignKey(Question_select, on_delete=models.CASCADE, related_name='options')
	text = models.CharField(max_length=128)
	vote_num = models.IntegerField(default=0)
	order = models.IntegerField(default=0)
	
	def __str__(self):
		return self.text


class Question_fill(models.Model):
	paper = models.ForeignKey(Paper, on_delete=models.CASCADE, related_name='fill_questions')
	title = models.CharField(max_length=128)
	order = models.IntegerField(default=0)
	is_required = models.BooleanField(default=True)
	
	def __str__(self):
		return self.title


class Question_fill_answer(models.Model):
	question = models.ForeignKey(Question_fill, on_delete=models.CASCADE, related_name='answers')
	answer = models.CharField(max_length=500)
	author = models.CharField(max_length=128, default='null')
	created_at = models.DateTimeField(default=timezone.now)
	
	def __str__(self):
		return self.answer[:50]


class Option_vote(models.Model):
	option = models.ForeignKey(Option, on_delete=models.CASCADE, related_name='votes')
	voter = models.CharField(max_length=128, default='null')
	created_at = models.DateTimeField(default=timezone.now)
	
	class Meta:
		indexes = [
			models.Index(fields=['voter', 'created_at']),
		]


class PaperSubmission(models.Model):
	paper = models.ForeignKey(Paper, on_delete=models.CASCADE, related_name='submissions')
	user = models.CharField(max_length=128)
	submitted_at = models.DateTimeField(default=timezone.now)
	is_duplicate = models.BooleanField(default=False)
	ip_address = models.CharField(max_length=64, blank=True, null=True)
	
	class Meta:
		indexes = [
			models.Index(fields=['paper', 'user', 'submitted_at']),
		]
	
	def __str__(self):
		return f"{self.user} - {self.paper.title}"


class PaperTemplate(models.Model):
	title = models.CharField(max_length=128)
	description = models.TextField(blank=True, null=True)
	category = models.CharField(max_length=32, choices=PAPER_CATEGORY, default='survey')
	tags = models.CharField(max_length=256, blank=True, null=True)
	questions_count = models.IntegerField(default=0)
	usage_count = models.IntegerField(default=0)
	creator = models.CharField(max_length=128, blank=True, null=True)
	is_public = models.BooleanField(default=True)
	created_at = models.DateTimeField(default=timezone.now)
	
	def __str__(self):
		return self.title
	
	def get_tags_list(self):
		if self.tags:
			return [tag.strip() for tag in self.tags.split(',')]
		return []


class UserBehavior(models.Model):
	BEHAVIOR_TYPES = (
		('create', '创建问卷'),
		('fill', '填写问卷'),
		('view', '查看问卷'),
		('use_template', '使用模板'),
	)
	
	user = models.CharField(max_length=128)
	behavior_type = models.CharField(max_length=32, choices=BEHAVIOR_TYPES)
	paper = models.ForeignKey(Paper, on_delete=models.SET_NULL, null=True, blank=True)
	template = models.ForeignKey(PaperTemplate, on_delete=models.SET_NULL, null=True, blank=True)
	category = models.CharField(max_length=32, blank=True, null=True)
	tags = models.CharField(max_length=256, blank=True, null=True)
	created_at = models.DateTimeField(default=timezone.now)
	
	class Meta:
		indexes = [
			models.Index(fields=['user', 'created_at']),
		]
	
	def __str__(self):
		return f"{self.user} - {self.behavior_type}"
