import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mypro.settings')
django.setup()

from paper.models import Paper, Question_select, Option, Question_fill, PaperDraft, UserAnswerHistory
from mission.models import Task

print("=" * 60)
print("测试后端数据")
print("=" * 60)

print("\n1. 检查模板数据:")
templates = Paper.objects.filter(is_template=True)
print(f"   找到 {templates.count()} 个模板:")
for t in templates:
    print(f"   - ID: {t.id}, 标题: {t.title}, 分类: {t.template_category}")
    qs_count = Question_select.objects.filter(paper=t).count()
    qf_count = Question_fill.objects.filter(paper=t).count()
    print(f"     选择题: {qs_count}, 填空题: {qf_count}")
    
    questions = Question_select.objects.filter(paper=t)
    for q in questions:
        print(f"     - 题目: {q.title}, 类型: {q.mytype}, 必填: {q.required}, 顺序: {q.order}")
        options = Option.objects.filter(question=q)
        for o in options:
            print(f"       选项 {o.order+1}: {o.text}")

print("\n2. 检查任务模型:")
tasks = Task.objects.all()
print(f"   找到 {tasks.count()} 个任务")

print("\n3. 检查草稿模型:")
drafts = PaperDraft.objects.all()
print(f"   找到 {drafts.count()} 个草稿")

print("\n4. 检查历史答案模型:")
histories = UserAnswerHistory.objects.all()
print(f"   找到 {histories.count()} 个历史答案")

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
