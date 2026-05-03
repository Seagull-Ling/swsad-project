from django.db import models
from django.utils import timezone

class Task(models.Model):
    STATUS_CHOICES = [
        ('pending', '待处理'),
        ('in_progress', '进行中'),
        ('completed', '已完成'),
        ('closed', '已关闭'),
    ]
    
    title = models.CharField(max_length=128)
    description = models.TextField(default='', blank=True)
    creater = models.CharField(max_length=128)
    responsible_user = models.CharField(max_length=128, default='', blank=True)
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default='pending')
    paper_id = models.IntegerField(null=True, blank=True)
    paper_title = models.CharField(max_length=128, default='', blank=True)
    total_responses_needed = models.IntegerField(default=0)
    current_responses = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)
    deadline = models.DateTimeField(null=True, blank=True)
    
    def get_completion_rate(self):
        if self.total_responses_needed == 0:
            return 0
        return int(self.current_responses / self.total_responses_needed * 100)
