import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mypro.settings')
django.setup()

from paper.models import Paper, Question_select, Option, Question_fill, PaperDraft, UserAnswerHistory
from mission.models import Task

print("=" * 70)
print("验证后端数据完整性")
print("=" * 70)

print("\n1. 检查 Paper 表 (问卷):")
papers = Paper.objects.all()
print(f"   总共有 {papers.count()} 个 Paper 记录")

templates = Paper.objects.filter(is_template=True)
print(f"   其中模板: {templates.count()} 个")
for t in templates:
    print(f"\n   - 模板: {t.title}")
    print(f"     分类: {t.template_category}")
    print(f"     描述: {t.template_description}")
    print(f"     选择题: {Question_select.objects.filter(paper=t).count()}")
    print(f"     填空题: {Question_fill.objects.filter(paper=t).count()}")

print("\n2. 检查 PaperDraft 表 (草稿):")
try:
    drafts = PaperDraft.objects.all()
    print(f"   表存在，当前有 {drafts.count()} 个草稿")
except Exception as e:
    print(f"   错误: {e}")

print("\n3. 检查 UserAnswerHistory 表 (历史答案):")
try:
    histories = UserAnswerHistory.objects.all()
    print(f"   表存在，当前有 {histories.count()} 个历史答案")
except Exception as e:
    print(f"   错误: {e}")

print("\n4. 检查 Task 表 (任务):")
try:
    tasks = Task.objects.all()
    print(f"   表存在，当前有 {tasks.count()} 个任务")
except Exception as e:
    print(f"   错误: {e}")

print("\n5. 检查新增字段:")
sample_paper = Paper.objects.first()
if sample_paper:
    print(f"   Paper.is_template 字段: {hasattr(sample_paper, 'is_template')}")
    print(f"   Paper.responsible_user 字段: {hasattr(sample_paper, 'responsible_user')}")
    print(f"   Paper.template_category 字段: {hasattr(sample_paper, 'template_category')}")

sample_qs = Question_select.objects.first()
if sample_qs:
    print(f"   Question_select.order 字段: {hasattr(sample_qs, 'order')}")
    print(f"   Question_select.required 字段: {hasattr(sample_qs, 'required')}")

sample_qf = Question_fill.objects.first()
if sample_qf:
    print(f"   Question_fill.order 字段: {hasattr(sample_qf, 'order')}")
    print(f"   Question_fill.required 字段: {hasattr(sample_qf, 'required')}")

print("\n" + "=" * 70)
print("验证完成")
print("=" * 70)
