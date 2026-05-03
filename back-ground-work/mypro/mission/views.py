from django.shortcuts import render
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
import json
from .models import Task
from paper.models import Paper

@csrf_exempt
@transaction.atomic
def create_task(request):
    if request.method == 'POST':
        if not request.session.get('is_signin'):
            resp = {'message': '请先登录', 'code': 1}
            return HttpResponse(json.dumps(resp), content_type="application/json")
        else:
            try:
                received_json_data = json.loads(request.body)
                title = received_json_data.get('title')
                description = received_json_data.get('description', '')
                responsible_user = received_json_data.get('responsible_user', '')
                paper_id = received_json_data.get('paper_id')
                paper_title = received_json_data.get('paper_title', '')
                total_responses_needed = received_json_data.get('total_responses_needed', 0)
                user = request.session['user_name']
                
                task = Task(
                    title=title,
                    description=description,
                    creater=user,
                    responsible_user=responsible_user,
                    paper_id=paper_id,
                    paper_title=paper_title,
                    total_responses_needed=total_responses_needed,
                    status='pending'
                )
                task.save()
                
                resp = {
                    'message': '创建任务成功',
                    'code': 3,
                    'task_id': task.id
                }
                return HttpResponse(json.dumps(resp), content_type="application/json")
            except Exception as e:
                print(e)
                resp = {'message': '创建任务失败', 'code': 2}
                return HttpResponse(json.dumps(resp), content_type="application/json")
    return HttpResponse("Hello, world.")

@csrf_exempt
@transaction.atomic
def query_tasks(request):
    if request.method == 'POST':
        if not request.session.get('is_signin'):
            resp = {'message': '请先登录', 'code': 1}
            return HttpResponse(json.dumps(resp), content_type="application/json")
        else:
            try:
                received_json_data = json.loads(request.body) if request.body else {}
                user = request.session['user_name']
                
                tasks = Task.objects.filter(
                    Q(creater=user) | Q(responsible_user=user)
                ).order_by('-created_at')
                
                task_list = []
                for task in tasks:
                    task_list.append({
                        'id': task.id,
                        'title': task.title,
                        'description': task.description,
                        'creater': task.creater,
                        'responsible_user': task.responsible_user,
                        'status': task.status,
                        'paper_id': task.paper_id,
                        'paper_title': task.paper_title,
                        'current_responses': task.current_responses,
                        'total_responses_needed': task.total_responses_needed,
                        'completion_rate': task.get_completion_rate(),
                        'created_at': task.created_at.strftime('%Y-%m-%d %H:%M:%S') if task.created_at else '',
                        'updated_at': task.updated_at.strftime('%Y-%m-%d %H:%M:%S') if task.updated_at else ''
                    })
                
                resp = {
                    'message': '获取任务成功',
                    'code': 3,
                    'tasks': task_list
                }
                return HttpResponse(json.dumps(resp), content_type="application/json")
            except Exception as e:
                print(e)
                resp = {'message': '获取任务失败', 'code': 2}
                return HttpResponse(json.dumps(resp), content_type="application/json")
    return HttpResponse("Hello, world.")

@csrf_exempt
@transaction.atomic
def update_task_status(request):
    if request.method == 'POST':
        if not request.session.get('is_signin'):
            resp = {'message': '请先登录', 'code': 1}
            return HttpResponse(json.dumps(resp), content_type="application/json")
        else:
            try:
                received_json_data = json.loads(request.body)
                task_id = received_json_data.get('task_id')
                status = received_json_data.get('status')
                user = request.session['user_name']
                
                task = Task.objects.get(id=task_id)
                
                if task.creater != user and task.responsible_user != user:
                    resp = {'message': '没有权限修改此任务', 'code': 4}
                    return HttpResponse(json.dumps(resp), content_type="application/json")
                
                task.status = status
                task.save()
                
                resp = {
                    'message': '更新任务状态成功',
                    'code': 3
                }
                return HttpResponse(json.dumps(resp), content_type="application/json")
            except Exception as e:
                print(e)
                resp = {'message': '更新任务失败', 'code': 2}
                return HttpResponse(json.dumps(resp), content_type="application/json")
    return HttpResponse("Hello, world.")