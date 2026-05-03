from django.shortcuts import render
from django.shortcuts import redirect
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
import json
from django.db import transaction
from django.db.models import Q
from collections import Counter
from .models import Paper
from .models import Question_select
from .models import Option
from .models import Question_fill
from .models import Question_fill_answer
from .models import Option_vote
from .models import PaperDraft
from .models import UserAnswerHistory
from mission.models import Task

@csrf_exempt
@transaction.atomic
def query(request):
	if request.method == 'POST':
		message = '醒醒，你还没登陆呢'
		if not request.session.get('is_signin'):
			resp = {'message': message,'code' : 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		else:
			message = '查询问卷成功'
			resp = {
			'message': message,
			'code' : 2
			}

			pl = list()

			paper = Paper.objects.filter(is_template=False)[:10]
			paper_num = 0
			pl = list()
			for p in paper:
				paper_num = paper_num + 1

				pd = dict()
				p_id = p.id
				title = p.title
				select_question_num = p.select_question_num
				fill_question_num = p.fill_question_num
				creater = p.creater
				responsible_user = p.responsible_user

				pd['id'] = p_id
				pd['title'] = title
				pd['select_question_num'] = select_question_num
				pd['fill_question_num'] = fill_question_num
				pd['creater'] = creater
				pd['responsible_user'] = responsible_user

				question = Question_select.objects.filter(paper=p).order_by('order')
				ql = list()

				for q in question:
					qd = dict()
					title = q.title
					option_num = q.option_num
					mytype = q.mytype
					qs_id = q.id
					required = q.required
					order = q.order

					qd['id'] = qs_id
					qd['title'] = title
					qd['option_num'] = option_num
					qd['mytype'] = mytype
					qd['required'] = required
					qd['order'] = order
					qd['option'] = list()

					option = Option.objects.filter(question=q).order_by('order')
					for o in option:
						od = dict()
						text = o.text
						vote_num = o.vote_num
						o_id = o.id

						od['text'] = text
						od['vote_num'] = vote_num
						od['id'] = o_id

						qd['option'].append(od)
					ql.append(qd)

				pd['Question_select'] = ql

				question_fill = Question_fill.objects.filter(paper=p).order_by('order')
				ql = list()
				for qf in question_fill:
					qd = dict()
					title = qf.title
					qf_id = qf.id
					required = qf.required
					order = qf.order
					qd['title'] = title
					qd['id'] = qf_id
					qd['required'] = required
					qd['order'] = order
					ql.append(qd)
				pd['Question_fill'] = ql

				pl.append(pd)
			resp['paper_num'] = paper_num
			resp['paper_list'] = pl

			
			return HttpResponse(json.dumps(resp), content_type="application/json")
	return HttpResponse("Hello, world. You're at the query paper.")

@csrf_exempt
@transaction.atomic
def create(request):
	if request.method == 'POST':
		message = '醒醒，你还没登陆呢'
		if not request.session.get('is_signin'):
			resp = {'message': message,'code' : 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		else:
			try:
				received_json_data = json.loads(request.body)
				p_title = received_json_data.get('title')
				select_question_num = received_json_data.get('select_question_num')
				fill_question_num = received_json_data.get('fill_question_num')
				question_select = received_json_data.get('Question_select')
				question_fill = received_json_data.get('Question_fill')
				creater = request.session['user_name']
				responsible_user = received_json_data.get('responsible_user', '')
				is_template = received_json_data.get('is_template', False)
				template_category = received_json_data.get('template_category', '')
				template_description = received_json_data.get('template_description', '')

				p = Paper(
					title=p_title, 
					select_question_num=select_question_num, 
					fill_question_num=fill_question_num, 
					creater=creater,
					responsible_user=responsible_user,
					is_template=is_template,
					template_category=template_category,
					template_description=template_description
				)
				p.save()
				
				if select_question_num > 0:
					for idx, q in enumerate(question_select):
						qs_title = q.get('title')
						option_num = q.get('option_num')
						mytype = q.get('mytype')
						option = q.get('option')
						required = q.get('required', True)
						order = q.get('order', idx)
						q1 = Question_select(
							paper=p, 
							title=qs_title, 
							option_num=option_num, 
							mytype=mytype,
							order=order,
							required=required
						)
						q1.save()
						if option_num >0:
							for o_idx, o in enumerate(option):
								text = o.get('text')
								o1 = Option(question=q1, text=text, vote_num=0, order=o_idx)
								o1.save()
				
				if fill_question_num > 0:
					for idx, q in enumerate(question_fill):
						qf_title = q.get('title')
						required = q.get('required', True)
						order = q.get('order', idx)
						q1 = Question_fill(
							paper=p, 
							title=qf_title,
							order=order,
							required=required
						)
						q1.save()
			except Exception as e:
				print(e)
				message = '格式不正确'
				resp = {'message': message,'code' : 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			else:
				message = '创建成功'
				resp = {'message': message,'code' : 3,
				'title':p_title,
				'id': p.id
				}
				return HttpResponse(json.dumps(resp), content_type="application/json")
	else:
		return HttpResponse("Hello, world. You're at the create paper.")

@csrf_exempt
@transaction.atomic
def delete(request):
	if request.method == 'POST':
		message = '醒醒，你还没登陆呢'
		if not request.session.get('is_signin'):
			resp = {'message': message,'code' : 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		else:
			received_json_data = json.loads(request.body)
			title = received_json_data.get('title')
			p_id = received_json_data.get('id')
			user = request.session['user_name']
			try:
				p = Paper.objects.get(id=p_id)
			except :
				message = '没有这张问卷'
				resp = {'message': message,'code' : 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			else:
				if p.creater == user:
					Paper.objects.get(id=p_id).delete()
					message = '删除成功'
					resp = {'message': message,'code' : 3}
					return HttpResponse(json.dumps(resp), content_type="application/json")
				else:
					message = '您不是本问卷的创建者，无法删除'
					resp = {'message': message,'code' : 4}
					return HttpResponse(json.dumps(resp), content_type="application/json")

	return HttpResponse("Hello, world. You're at the delete paper.")

@csrf_exempt
@transaction.atomic
def fill(request):
	if request.method == 'POST':
		message = '醒醒，你还没登陆呢'
		if not request.session.get('is_signin'):
			resp = {'message': message,'code' : 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		else:
			try:
				received_json_data = json.loads(request.body)
				p_id = received_json_data.get('id')
				question_select = received_json_data.get('Question_select')
				question_fill = received_json_data.get('Question_fill')
				user = request.session['user_name']
				
				paper = Paper.objects.get(id=p_id)
				
				for qs in question_select:
					qs_id = qs.get('id')
					ol = qs.get('option')
					
					try:
						question_obj = Question_select.objects.get(id=qs_id)
					except:
						continue
					
					for o in ol:
						o_id = o.get('id')
						is_select = o.get('select', False)
						if is_select:
							try:
								option = Option.objects.get(id=o_id)
								option.vote_num = option.vote_num + 1
								option.save()
								o_v = Option_vote(option=option, voter=user)
								o_v.save()
								
								history = UserAnswerHistory(
									user=user,
									question_title=question_obj.title,
									question_type=question_obj.mytype,
									answer=option.text,
									paper_id=p_id
								)
								history.save()
							except Exception as e:
								print(e)
								continue

				for qf in question_fill:
					qf_id = qf.get('id')
					answer = qf.get('answer')
					
					try:
						question = Question_fill.objects.get(id=qf_id)
					except:
						continue
					
					if answer:
						question_fill_answer = Question_fill_answer(question=question, answer=answer, author=user)
						question_fill_answer.save()
						
						history = UserAnswerHistory(
							user=user,
							question_title=question.title,
							question_type='填空',
							answer=answer,
							paper_id=p_id
						)
						history.save()
				
				try:
					task = Task.objects.get(paper_id=p_id)
					task.current_responses = task.current_responses + 1
					if task.current_responses >= task.total_responses_needed and task.total_responses_needed > 0:
						task.status = 'completed'
					task.save()
				except:
					pass
				
				try:
					PaperDraft.objects.filter(paper_id=p_id, user=user).delete()
				except:
					pass

				message = '提交成功'
				resp = {'message': message,'code' : 3}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			except Exception as e:
				print(e)
				message = '格式不正确'
				resp = {'message': message,'code' : 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")

	return HttpResponse("Hello, world. You're at the fill paper.")

@csrf_exempt
@transaction.atomic
def get_templates(request):
	if request.method == 'POST':
		message = '醒醒，你还没登陆呢'
		if not request.session.get('is_signin'):
			resp = {'message': message,'code' : 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		else:
			try:
				received_json_data = json.loads(request.body) if request.body else {}
				category = received_json_data.get('category', '')
				
				if category:
					templates = Paper.objects.filter(is_template=True, template_category=category)
				else:
					templates = Paper.objects.filter(is_template=True)
				
				template_list = []
				for t in templates:
					td = {
						'id': t.id,
						'title': t.title,
						'category': t.template_category,
						'description': t.template_description,
						'creater': t.creater,
						'select_question_num': t.select_question_num,
						'fill_question_num': t.fill_question_num
					}
					
					qs_list = []
					questions_select = Question_select.objects.filter(paper=t).order_by('order')
					for qs in questions_select:
						options = []
						for o in Option.objects.filter(question=qs).order_by('order'):
							options.append({'text': o.text})
						qs_list.append({
							'title': qs.title,
							'type': qs.mytype,
							'option_num': qs.option_num,
							'options': options,
							'required': qs.required,
							'order': qs.order
						})
					
					qf_list = []
					questions_fill = Question_fill.objects.filter(paper=t).order_by('order')
					for qf in questions_fill:
						qf_list.append({
							'title': qf.title,
							'required': qf.required,
							'order': qf.order
						})
					
					td['Question_select'] = qs_list
					td['Question_fill'] = qf_list
					template_list.append(td)
				
				resp = {
					'message': '获取模板成功',
					'code': 3,
					'templates': template_list
				}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			except Exception as e:
				print(e)
				resp = {'message': '获取模板失败', 'code': 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")
	return HttpResponse("Hello, world.")

@csrf_exempt
@transaction.atomic
def copy_template(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		else:
			try:
				received_json_data = json.loads(request.body)
				template_id = received_json_data.get('template_id')
				new_title = received_json_data.get('new_title', '')
				user = request.session['user_name']
				
				template = Paper.objects.get(id=template_id, is_template=True)
				
				if not new_title:
					new_title = template.title + ' (副本)'
				
				new_paper = Paper(
					title=new_title,
					select_question_num=template.select_question_num,
					fill_question_num=template.fill_question_num,
					creater=user,
					is_template=False
				)
				new_paper.save()
				
				template_qs = Question_select.objects.filter(paper=template).order_by('order')
				for qs in template_qs:
					new_qs = Question_select(
						paper=new_paper,
						title=qs.title,
						option_num=qs.option_num,
						mytype=qs.mytype,
						order=qs.order,
						required=qs.required
					)
					new_qs.save()
					
					for o in Option.objects.filter(question=qs).order_by('order'):
						Option.objects.create(
							question=new_qs,
							text=o.text,
							vote_num=0,
							order=o.order
						)
				
				template_qf = Question_fill.objects.filter(paper=template).order_by('order')
				for qf in template_qf:
					Question_fill.objects.create(
						paper=new_paper,
						title=qf.title,
						order=qf.order,
						required=qf.required
					)
				
				resp = {
					'message': '复制模板成功',
					'code': 3,
					'paper_id': new_paper.id,
					'title': new_title
				}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			except Exception as e:
				print(e)
				resp = {'message': '复制模板失败', 'code': 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")
	return HttpResponse("Hello, world.")

@csrf_exempt
@transaction.atomic
def save_draft(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		else:
			try:
				received_json_data = json.loads(request.body)
				paper_id = received_json_data.get('paper_id')
				title = received_json_data.get('title', '未命名问卷')
				questions = received_json_data.get('questions', [])
				user = request.session['user_name']
				
				if paper_id:
					try:
						draft = PaperDraft.objects.get(paper_id=paper_id, user=user)
					except:
						draft = PaperDraft(paper_id=paper_id, user=user)
				else:
					draft = PaperDraft(user=user)
				
				draft.title = title
				draft.set_questions(questions)
				draft.save()
				
				resp = {
					'message': '保存草稿成功',
					'code': 3,
					'draft_id': draft.id
				}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			except Exception as e:
				print(e)
				resp = {'message': '保存草稿失败', 'code': 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")
	return HttpResponse("Hello, world.")

@csrf_exempt
@transaction.atomic
def get_draft(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		else:
			try:
				received_json_data = json.loads(request.body) if request.body else {}
				paper_id = received_json_data.get('paper_id')
				draft_id = received_json_data.get('draft_id')
				user = request.session['user_name']
				
				draft = None
				if draft_id:
					draft = PaperDraft.objects.get(id=draft_id, user=user)
				elif paper_id:
					draft = PaperDraft.objects.filter(paper_id=paper_id, user=user).first()
				else:
					drafts = PaperDraft.objects.filter(user=user).order_by('-updated_at')
					draft_list = []
					for d in drafts:
						draft_list.append({
							'id': d.id,
							'paper_id': d.paper_id,
							'title': d.title,
							'updated_at': d.updated_at.strftime('%Y-%m-%d %H:%M:%S') if d.updated_at else ''
						})
					resp = {
						'message': '获取草稿列表成功',
						'code': 3,
						'drafts': draft_list
					}
					return HttpResponse(json.dumps(resp), content_type="application/json")
				
				if draft:
					resp = {
						'message': '获取草稿成功',
						'code': 3,
						'draft': {
							'id': draft.id,
							'paper_id': draft.paper_id,
							'title': draft.title,
							'questions': draft.get_questions(),
							'updated_at': draft.updated_at.strftime('%Y-%m-%d %H:%M:%S') if draft.updated_at else ''
						}
					}
					return HttpResponse(json.dumps(resp), content_type="application/json")
				else:
					resp = {'message': '没有找到草稿', 'code': 2}
					return HttpResponse(json.dumps(resp), content_type="application/json")
			except Exception as e:
				print(e)
				resp = {'message': '获取草稿失败', 'code': 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")
	return HttpResponse("Hello, world.")

@csrf_exempt
@transaction.atomic
def delete_draft(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		else:
			try:
				received_json_data = json.loads(request.body)
				draft_id = received_json_data.get('draft_id')
				user = request.session['user_name']
				
				draft = PaperDraft.objects.get(id=draft_id, user=user)
				draft.delete()
				
				resp = {'message': '删除草稿成功', 'code': 3}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			except Exception as e:
				print(e)
				resp = {'message': '删除草稿失败', 'code': 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")
	return HttpResponse("Hello, world.")

@csrf_exempt
@transaction.atomic
def get_answer_history(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		else:
			try:
				received_json_data = json.loads(request.body)
				question_titles = received_json_data.get('question_titles', [])
				user = request.session['user_name']
				
				history_dict = {}
				for title in question_titles:
					histories = UserAnswerHistory.objects.filter(
						user=user,
						question_title=title
					).order_by('-created_at')[:10]
					
					if histories:
						answers = [h.answer for h in histories]
						answer_counts = Counter(answers)
						most_common = answer_counts.most_common(1)
						
						history_dict[title] = {
							'latest': histories[0].answer,
							'most_common': most_common[0][0] if most_common else None,
							'question_type': histories[0].question_type
						}
				
				resp = {
					'message': '获取历史答案成功',
					'code': 3,
					'history': history_dict
				}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			except Exception as e:
				print(e)
				resp = {'message': '获取历史答案失败', 'code': 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")
	return HttpResponse("Hello, world.")

@csrf_exempt
@transaction.atomic
def get_paper_progress(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		else:
			try:
				received_json_data = json.loads(request.body)
				paper_id = received_json_data.get('paper_id')
				user = request.session['user_name']
				
				paper = Paper.objects.get(id=paper_id)
				
				total_responses = 0
				select_questions = Question_select.objects.filter(paper=paper)
				for q in select_questions:
					options = Option.objects.filter(question=q)
					for o in options:
						total_responses += o.vote_num
				
				fill_responses = Question_fill_answer.objects.filter(
					question__paper=paper
				).count()
				
				tasks = Task.objects.filter(paper_id=paper_id)
				task_info = []
				for task in tasks:
					task_info.append({
						'id': task.id,
						'title': task.title,
						'status': task.status,
						'responsible_user': task.responsible_user,
						'current_responses': task.current_responses,
						'total_responses_needed': task.total_responses_needed,
						'completion_rate': task.get_completion_rate()
					})
				
				resp = {
					'message': '获取进度成功',
					'code': 3,
					'paper': {
						'id': paper.id,
						'title': paper.title,
						'creater': paper.creater,
						'responsible_user': paper.responsible_user
					},
					'total_responses': total_responses,
					'fill_responses': fill_responses,
					'tasks': task_info
				}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			except Exception as e:
				print(e)
				resp = {'message': '获取进度失败', 'code': 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")
	return HttpResponse("Hello, world.")
















