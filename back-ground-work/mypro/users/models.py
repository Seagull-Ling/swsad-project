from django.db import models
from django.utils import timezone

ROLE_CHOICES = (
    ('user', '普通用户'),
    ('admin', '管理员'),
)

class User(models.Model):

	gender = (
	    ('male', '男'),
	    ('female', '女')
	)

	name = models.CharField(max_length=128, unique=True)
	password = models.CharField(max_length=256, default='123456')
	email = models.EmailField(default='asd@asd')
	sex = models.CharField(max_length=32, choices=gender, default='男')
	role = models.CharField(max_length=32, choices=ROLE_CHOICES, default='user')
	created_at = models.DateTimeField(default=timezone.now)

	def __str__(self):
		return self.name
	
	def is_admin(self):
		return self.role == 'admin'