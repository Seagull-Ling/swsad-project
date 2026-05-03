from django.shortcuts import render
from django.shortcuts import redirect
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from django.db.models import Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
import json
from collections import defaultdict, Counter
import re

from .models import Paper, Question_select, Option, Question_fill, Question_fill_answer, Option_vote
from .models import PaperSubmission, PaperTemplate, UserBehavior, PAPER_CATEGORY, PAPER_STATUS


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

			paper = Paper.objects.all()[:10]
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

				pd['id'] = p_id
				pd['title'] = title
				pd['select_question_num'] = select_question_num
				pd['fill_question_num'] = fill_question_num
				pd['creater'] = creater
				pd['category'] = p.category
				pd['tags'] = p.tags
				pd['status'] = p.status
				pd['created_at'] = p.created_at.strftime('%Y-%m-%d %H:%M:%S') if p.created_at else None
				pd['total_responses'] = p.get_total_responses()

				question = Question_select.objects.filter(paper=p)
				ql = list()

				for q in question:
					qd = dict()
					title = q.title
					option_num = q.option_num
					mytype = q.mytype
					qs_id = q.id

					qd['id'] = qs_id
					qd['title'] = title
					qd['option_num'] = option_num
					qd['mytype'] = mytype
					qd['question_type'] = q.question_type
					qd['option'] = list()

					option = Option.objects.filter(question=q)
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

				question_fill = Question_fill.objects.filter(paper=p)
				ql = list()
				for qf in question_fill:
					qd = dict()
					title = qf.title
					qf_id = qf.id
					qd['title'] = title
					qd['id'] = qf_id
					ql.append(qd)
				pd['Question_fill'] = ql

				pl.append(pd)
			resp['paper_num'] = paper_num
			resp['paper_list'] = pl

			
			return HttpResponse(json.dumps(resp, default=str), content_type="application/json")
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
				category = received_json_data.get('category', 'survey')
				tags = received_json_data.get('tags', '')
				description = received_json_data.get('description', '')

				p = Paper(
					title=p_title, 
					select_question_num=select_question_num, 
					fill_question_num=fill_question_num, 
					creater=creater,
					category=category,
					tags=tags,
					description=description
				)
				p.save()
				
				log_user_behavior_internal(creater, 'create', paper=p, category=category, tags=tags)
				
				if select_question_num > 0:
					for q in question_select:
						qs_title = q.get('title')
						option_num = q.get('option_num')
						mytype = q.get('mytype')
						question_type = q.get('question_type', 'single')
						option = q.get('option')
						q1 = Question_select(
							paper=p, 
							title=qs_title, 
							option_num=option_num, 
							mytype=mytype,
							question_type=question_type
						)
						q1.save()
						if option_num >0:
							for o in option:
								text = o.get('text')
								o1 = Option(question=q1, text=text, vote_num=0)
								o1.save()
				if fill_question_num > 0:
					for q in question_fill:
						qf_title = q.get('title')
						q1 = Question_fill(paper=p, title=qf_title)
						q1.save()
			except Exception as e:
				print(str(e))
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
			received_json_data = json.loads(request.body)
			p_id = received_json_data.get('id')
			question_select = received_json_data.get('Question_select')
			question_fill = received_json_data.get('Question_fill')
			voter = request.session['user_name']
			
			try:
				paper = Paper.objects.get(id=p_id)
			except:
				message = '问卷不存在'
				resp = {'message': message,'code' : 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			
			submission = PaperSubmission(
				paper=paper,
				user=voter,
				ip_address=request.META.get('REMOTE_ADDR', '')
			)
			submission.save()
			
			log_user_behavior_internal(voter, 'fill', paper=paper, category=paper.category, tags=paper.tags)

			i = len(question_select)
			while (i > 0):
				i = i - 1
				qs = question_select[i]
				qs_id = qs.get('id')
				mytype = qs.get('mytype')
				ol = qs.get('option')
				j = len(ol)
				while (j > 0):
					j = j - 1
					o = ol[j]
					o_id = o.get('id')
					is_select = o.get('is_select')
					if (is_select == 'yes'):

						try:
							option = Option.objects.get(id = o_id)
						except :
							message = '格式不正确'
							resp = {'message': message,'code' : 2}
							return HttpResponse(json.dumps(resp), content_type="application/json")
						else:
							option.vote_num = option.vote_num + 1
							option.save()
							o_v = Option_vote(option=option, voter=voter)
							o_v.save()


			i = len(question_fill)
			while (i > 0):
				i = i -1
				qf = question_fill[i]
				qf_id = qf.get('id')
				answer = qf.get('answer')
				author = request.session['user_name'] 
				try:
					question = Question_fill.objects.get(id = qf_id)
				except:
					message = '格式不正确'
					resp = {'message': message,'code' : 2}
					return HttpResponse(json.dumps(resp), content_type="application/json")
				else:
					question_fill_answer = Question_fill_answer(question = question, answer=answer, author=author )
					question_fill_answer.save()

			message = '提交成功'
			resp = {'message': message,'code' : 3, 'submission_id': submission.id}
			return HttpResponse(json.dumps(resp), content_type="application/json")

	return HttpResponse("Hello, world. You're at the delete paper.")


@csrf_exempt
@transaction.atomic
def publish(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录','code' : 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		received_json_data = json.loads(request.body)
		paper_id = received_json_data.get('paper_id')
		user_name = request.session['user_name']
		
		try:
			paper = Paper.objects.get(id=paper_id)
		except Paper.DoesNotExist:
			resp = {'message': '问卷不存在', 'code': 2}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		if paper.creater != user_name:
			resp = {'message': '只有创建者才能发布问卷', 'code': 3}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		paper.status = 'published'
		paper.save()
		
		resp = {'message': '发布成功', 'code': 0}
		return HttpResponse(json.dumps(resp), content_type="application/json")


@csrf_exempt
@transaction.atomic
def close(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录','code' : 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		received_json_data = json.loads(request.body)
		paper_id = received_json_data.get('paper_id')
		user_name = request.session['user_name']
		
		try:
			paper = Paper.objects.get(id=paper_id)
		except Paper.DoesNotExist:
			resp = {'message': '问卷不存在', 'code': 2}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		if paper.creater != user_name:
			resp = {'message': '只有创建者才能关闭问卷', 'code': 3}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		paper.status = 'closed'
		paper.save()
		
		resp = {'message': '关闭成功', 'code': 0}
		return HttpResponse(json.dumps(resp), content_type="application/json")


def log_user_behavior_internal(user_name, behavior_type, paper=None, template=None, category=None, tags=None):
	try:
		behavior = UserBehavior(
			user=user_name,
			behavior_type=behavior_type,
			paper=paper,
			template=template,
			category=category,
			tags=tags
		)
		behavior.save()
	except:
		pass


@csrf_exempt
def log_user_behavior(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		try:
			received_json_data = json.loads(request.body)
			user_name = request.session['user_name']
			behavior_type = received_json_data.get('behavior_type')
			paper_id = received_json_data.get('paper_id')
			template_id = received_json_data.get('template_id')
			
			paper = None
			template = None
			category = None
			tags = None
			
			if paper_id:
				try:
					paper = Paper.objects.get(id=paper_id)
					category = paper.category
					tags = paper.tags
				except Paper.DoesNotExist:
					pass
			
			if template_id:
				try:
					template = PaperTemplate.objects.get(id=template_id)
					category = category or template.category
					tags = tags or template.tags
				except PaperTemplate.DoesNotExist:
					pass
			
			log_user_behavior_internal(user_name, behavior_type, paper, template, category, tags)
			
			resp = {'message': '记录成功', 'code': 0}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		except Exception as e:
			resp = {'message': str(e), 'code': 2}
			return HttpResponse(json.dumps(resp), content_type="application/json")


@csrf_exempt
def get_recommendations(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		user_name = request.session['user_name']
		
		user_behaviors = UserBehavior.objects.filter(user=user_name).order_by('-created_at')[:50]
		
		category_count = Counter()
		tag_count = Counter()
		created_papers = []
		filled_papers = []
		
		for behavior in user_behaviors:
			if behavior.category:
				category_count[behavior.category] += 1
			if behavior.tags:
				for tag in behavior.tags.split(','):
					tag = tag.strip()
					if tag:
						tag_count[tag] += 1
			if behavior.paper:
				if behavior.behavior_type == 'create':
					created_papers.append(behavior.paper)
				elif behavior.behavior_type == 'fill':
					filled_papers.append(behavior.paper)
		
		top_categories = [cat for cat, _ in category_count.most_common(3)]
		top_tags = [tag for tag, _ in tag_count.most_common(5)]
		
		recommendations = []
		
		template_query = PaperTemplate.objects.filter(is_public=True)
		if top_categories:
			template_query = template_query.filter(Q(category__in=top_categories) | Q(tags__icontains=','.join(top_tags)))
		
		for template in template_query[:10]:
			reason_parts = []
			if top_categories and template.category in top_categories:
				reason_parts.append(f"根据您的历史分类偏好（{dict(PAPER_CATEGORY).get(template.category, template.category)}）")
			if top_tags:
				template_tags = template.get_tags_list()
				matched_tags = [t for t in template_tags if t in top_tags]
				if matched_tags:
					reason_parts.append(f"标签匹配：{', '.join(matched_tags)}")
			if not reason_parts:
				reason_parts.append("热门推荐")
			
			recommendations.append({
				'type': 'template',
				'id': template.id,
				'title': template.title,
				'description': template.description,
				'category': template.category,
				'category_name': dict(PAPER_CATEGORY).get(template.category, template.category),
				'tags': template.tags,
				'usage_count': template.usage_count,
				'questions_count': template.questions_count,
				'reason': '，'.join(reason_parts)
			})
		
		exclude_ids = [p.id for p in created_papers] + [p.id for p in filled_papers]
		paper_query = Paper.objects.filter(
			status='published'
		).exclude(id__in=exclude_ids)
		
		if top_categories:
			paper_query = paper_query.filter(Q(category__in=top_categories) | Q(tags__icontains=','.join(top_tags)))
		
		for paper in paper_query[:10]:
			if paper.creater == user_name:
				continue
			reason_parts = []
			if top_categories and paper.category in top_categories:
				reason_parts.append(f"根据您的历史分类偏好（{dict(PAPER_CATEGORY).get(paper.category, paper.category)}）")
			if paper.creater:
				reason_parts.append(f"创建者：{paper.creater}")
			
			recommendations.append({
				'type': 'paper',
				'id': paper.id,
				'title': paper.title,
				'description': paper.description,
				'category': paper.category,
				'category_name': dict(PAPER_CATEGORY).get(paper.category, paper.category),
				'tags': paper.tags,
				'creater': paper.creater,
				'total_responses': paper.get_total_responses(),
				'reason': '，'.join(reason_parts)
			})
		
		recommendations.sort(key=lambda x: x.get('usage_count', 0) + x.get('total_responses', 0), reverse=True)
		
		resp = {
			'message': '获取推荐成功',
			'code': 0,
			'recommendations': recommendations[:10],
			'user_preferences': {
				'top_categories': top_categories,
				'top_tags': top_tags
			}
		}
		return HttpResponse(json.dumps(resp, default=str), content_type="application/json")


@csrf_exempt
def list_templates(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		templates = PaperTemplate.objects.filter(is_public=True).order_by('-usage_count', '-created_at')
		
		template_list = []
		for t in templates:
			template_list.append({
				'id': t.id,
				'title': t.title,
				'description': t.description,
				'category': t.category,
				'category_name': dict(PAPER_CATEGORY).get(t.category, t.category),
				'tags': t.tags,
				'usage_count': t.usage_count,
				'questions_count': t.questions_count,
				'created_at': t.created_at.strftime('%Y-%m-%d %H:%M:%S') if t.created_at else None
			})
		
		resp = {
			'message': '获取模板列表成功',
			'code': 0,
			'templates': template_list
		}
		return HttpResponse(json.dumps(resp, default=str), content_type="application/json")


@csrf_exempt
def get_template(request, template_id):
	if request.method == 'GET':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		try:
			template = PaperTemplate.objects.get(id=template_id)
		except PaperTemplate.DoesNotExist:
			resp = {'message': '模板不存在', 'code': 2}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		template.usage_count += 1
		template.save()
		
		resp = {
			'message': '获取模板成功',
			'code': 0,
			'template': {
				'id': template.id,
				'title': template.title,
				'description': template.description,
				'category': template.category,
				'tags': template.tags,
				'usage_count': template.usage_count,
				'questions_count': template.questions_count
			}
		}
		return HttpResponse(json.dumps(resp, default=str), content_type="application/json")


@csrf_exempt
def dashboard_overview(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		user_name = request.session['user_name']
		is_admin = False
		
		try:
			from users.models import User
			user = User.objects.get(name=user_name)
			is_admin = user.is_admin()
		except:
			pass
		
		if is_admin:
			total_papers = Paper.objects.count()
			published_papers = Paper.objects.filter(status='published').count()
			draft_papers = Paper.objects.filter(status='draft').count()
			closed_papers = Paper.objects.filter(status='closed').count()
			
			total_submissions = PaperSubmission.objects.count()
			unique_users = PaperSubmission.objects.values('user').distinct().count()
			duplicate_submissions = PaperSubmission.objects.filter(is_duplicate=True).count()
			
			total_users = User.objects.count()
		else:
			total_papers = Paper.objects.filter(creater=user_name).count()
			published_papers = Paper.objects.filter(creater=user_name, status='published').count()
			draft_papers = Paper.objects.filter(creater=user_name, status='draft').count()
			closed_papers = Paper.objects.filter(creater=user_name, status='closed').count()
			
			user_papers = Paper.objects.filter(creater=user_name)
			total_submissions = PaperSubmission.objects.filter(paper__in=user_papers).count()
			unique_users = PaperSubmission.objects.filter(paper__in=user_papers).values('user').distinct().count()
			duplicate_submissions = PaperSubmission.objects.filter(paper__in=user_papers, is_duplicate=True).count()
			
			total_users = None
		
		category_stats = []
		for cat_code, cat_name in PAPER_CATEGORY:
			if is_admin:
				count = Paper.objects.filter(category=cat_code).count()
			else:
				count = Paper.objects.filter(creater=user_name, category=cat_code).count()
			category_stats.append({
				'code': cat_code,
				'name': cat_name,
				'count': count
			})
		
		last_7_days = []
		for i in range(6, -1, -1):
			date = timezone.now() - timedelta(days=i)
			date_str = date.strftime('%Y-%m-%d')
			next_date = date + timedelta(days=1)
			
			if is_admin:
				submission_count = PaperSubmission.objects.filter(
					submitted_at__gte=date,
					submitted_at__lt=next_date
				).count()
				paper_count = Paper.objects.filter(
					created_at__gte=date,
					created_at__lt=next_date
				).count()
			else:
				user_papers = Paper.objects.filter(creater=user_name)
				submission_count = PaperSubmission.objects.filter(
					paper__in=user_papers,
					submitted_at__gte=date,
					submitted_at__lt=next_date
				).count()
				paper_count = Paper.objects.filter(
					creater=user_name,
					created_at__gte=date,
					created_at__lt=next_date
				).count()
			
			last_7_days.append({
				'date': date_str,
				'submissions': submission_count,
				'papers_created': paper_count
			})
		
		resp = {
			'message': '获取概览成功',
			'code': 0,
			'is_admin': is_admin,
			'summary': {
				'total_papers': total_papers,
				'published_papers': published_papers,
				'draft_papers': draft_papers,
				'closed_papers': closed_papers,
				'total_submissions': total_submissions,
				'unique_users': unique_users,
				'duplicate_submissions': duplicate_submissions,
				'total_users': total_users
			},
			'category_stats': category_stats,
			'last_7_days': last_7_days
		}
		return HttpResponse(json.dumps(resp, default=str), content_type="application/json")


@csrf_exempt
def paper_statistics(request, paper_id):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		user_name = request.session['user_name']
		is_admin = False
		
		try:
			from users.models import User
			user = User.objects.get(name=user_name)
			is_admin = user.is_admin()
		except:
			pass
		
		try:
			paper = Paper.objects.get(id=paper_id)
		except Paper.DoesNotExist:
			resp = {'message': '问卷不存在', 'code': 2}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		if not is_admin and paper.creater != user_name:
			resp = {'message': '只有管理员和创建者可以查看统计', 'code': 3}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		select_questions = Question_select.objects.filter(paper=paper).order_by('order', 'id')
		fill_questions = Question_fill.objects.filter(paper=paper).order_by('order', 'id')
		submissions = PaperSubmission.objects.filter(paper=paper)
		
		question_stats = []
		
		for q in select_questions:
			options = Option.objects.filter(question=q).order_by('order', 'id')
			total_votes = sum(opt.vote_num for opt in options)
			
			option_stats = []
			for opt in options:
				percentage = round((opt.vote_num / total_votes * 100), 2) if total_votes > 0 else 0
				option_stats.append({
					'id': opt.id,
					'text': opt.text,
					'vote_num': opt.vote_num,
					'percentage': percentage
				})
			
			average_rating = None
			if q.question_type == 'rating' and total_votes > 0:
				rating_sum = 0
				for opt in options:
					try:
						rating_value = int(opt.text)
						rating_sum += rating_value * opt.vote_num
					except:
						pass
				if total_votes > 0:
					average_rating = round(rating_sum / total_votes, 2)
			
			question_stats.append({
				'id': q.id,
				'title': q.title,
				'type': q.question_type,
				'type_name': q.mytype,
				'total_votes': total_votes,
				'options': option_stats,
				'average_rating': average_rating
			})
		
		fill_stats = []
		for q in fill_questions:
			answers = Question_fill_answer.objects.filter(question=q)
			all_text = ' '.join([a.answer for a in answers])
			
			words = re.findall(r'[\u4e00-\u9fa5]+', all_text)
			word_counter = Counter(words)
			top_keywords = word_counter.most_common(20)
			
			answer_list = []
			for a in answers[:50]:
				answer_list.append({
					'author': a.author,
					'answer': a.answer,
					'created_at': a.created_at.strftime('%Y-%m-%d %H:%M:%S') if a.created_at else None
				})
			
			fill_stats.append({
				'id': q.id,
				'title': q.title,
				'total_answers': len(answers),
				'keywords': [{'word': word, 'count': count} for word, count in top_keywords],
				'recent_answers': answer_list
			})
		
		submission_trend = []
		for i in range(6, -1, -1):
			date = timezone.now() - timedelta(days=i)
			date_str = date.strftime('%Y-%m-%d')
			next_date = date + timedelta(days=1)
			count = submissions.filter(
				submitted_at__gte=date,
				submitted_at__lt=next_date
			).count()
			submission_trend.append({
				'date': date_str,
				'count': count
			})
		
		resp = {
			'message': '获取问卷统计成功',
			'code': 0,
			'paper': {
				'id': paper.id,
				'title': paper.title,
				'category': paper.category,
				'status': paper.status,
				'creater': paper.creater,
				'created_at': paper.created_at.strftime('%Y-%m-%d %H:%M:%S') if paper.created_at else None
			},
			'summary': {
				'total_submissions': submissions.count(),
				'unique_users': submissions.values('user').distinct().count(),
				'duplicate_count': submissions.filter(is_duplicate=True).count()
			},
			'select_questions': question_stats,
			'fill_questions': fill_stats,
			'submission_trend': submission_trend
		}
		return HttpResponse(json.dumps(resp, default=str), content_type="application/json")


@csrf_exempt
def cross_analysis(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		try:
			received_json_data = json.loads(request.body)
			paper_id = received_json_data.get('paper_id')
			question1_id = received_json_data.get('question1_id')
			question2_id = received_json_data.get('question2_id')
			
			user_name = request.session['user_name']
			is_admin = False
			try:
				from users.models import User
				user = User.objects.get(name=user_name)
				is_admin = user.is_admin()
			except:
				pass
			
			try:
				paper = Paper.objects.get(id=paper_id)
			except Paper.DoesNotExist:
				resp = {'message': '问卷不存在', 'code': 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			
			if not is_admin and paper.creater != user_name:
				resp = {'message': '权限不足', 'code': 3}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			
			try:
				q1 = Question_select.objects.get(id=question1_id, paper=paper)
				q2 = Question_select.objects.get(id=question2_id, paper=paper)
			except Question_select.DoesNotExist:
				resp = {'message': '题目不存在', 'code': 4}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			
			q1_options = list(Option.objects.filter(question=q1).order_by('id'))
			q2_options = list(Option.objects.filter(question=q2).order_by('id'))
			
			cross_table = defaultdict(lambda: defaultdict(int))
			
			all_votes_q1 = Option_vote.objects.filter(option__question=q1).order_by('voter', 'created_at')
			all_votes_q2 = Option_vote.objects.filter(option__question=q2).order_by('voter', 'created_at')
			
			voter_choices_q1 = defaultdict(list)
			voter_choices_q2 = defaultdict(list)
			
			for vote in all_votes_q1:
				voter_choices_q1[vote.voter].append(vote.option.id)
			
			for vote in all_votes_q2:
				voter_choices_q2[vote.voter].append(vote.option.id)
			
			common_voters = set(voter_choices_q1.keys()) & set(voter_choices_q2.keys())
			
			for voter in common_voters:
				for opt1_id in voter_choices_q1[voter]:
					for opt2_id in voter_choices_q2[voter]:
						cross_table[opt1_id][opt2_id] += 1
			
			result = {
				'question1': {
					'id': q1.id,
					'title': q1.title,
					'options': [{'id': o.id, 'text': o.text} for o in q1_options]
				},
				'question2': {
					'id': q2.id,
					'title': q2.title,
					'options': [{'id': o.id, 'text': o.text} for o in q2_options]
				},
				'cross_data': [],
				'common_respondents': len(common_voters)
			}
			
			for opt1 in q1_options:
				row = {
					'option1_id': opt1.id,
					'option1_text': opt1.text,
					'values': []
				}
				total = sum(cross_table[opt1.id].values())
				for opt2 in q2_options:
					count = cross_table[opt1.id][opt2.id]
					percentage = round((count / total * 100), 2) if total > 0 else 0
					row['values'].append({
						'option2_id': opt2.id,
						'option2_text': opt2.text,
						'count': count,
						'percentage': percentage
					})
				result['cross_data'].append(row)
			
			resp = {
				'message': '交叉分析成功',
				'code': 0,
				'result': result
			}
			return HttpResponse(json.dumps(resp, default=str), content_type="application/json")
			
		except Exception as e:
			resp = {'message': str(e), 'code': 5}
			return HttpResponse(json.dumps(resp), content_type="application/json")


@csrf_exempt
def trend_analysis(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		try:
			received_json_data = json.loads(request.body)
			paper_id = received_json_data.get('paper_id')
			days = received_json_data.get('days', 30)
			
			user_name = request.session['user_name']
			is_admin = False
			try:
				from users.models import User
				user = User.objects.get(name=user_name)
				is_admin = user.is_admin()
			except:
				pass
			
			if paper_id:
				try:
					paper = Paper.objects.get(id=paper_id)
				except Paper.DoesNotExist:
					resp = {'message': '问卷不存在', 'code': 2}
					return HttpResponse(json.dumps(resp), content_type="application/json")
				
				if not is_admin and paper.creater != user_name:
					resp = {'message': '权限不足', 'code': 3}
					return HttpResponse(json.dumps(resp), content_type="application/json")
				
				submissions = PaperSubmission.objects.filter(paper=paper)
			else:
				if is_admin:
					submissions = PaperSubmission.objects.all()
				else:
					user_papers = Paper.objects.filter(creater=user_name)
					submissions = PaperSubmission.objects.filter(paper__in=user_papers)
			
			trend_data = []
			for i in range(days - 1, -1, -1):
				date = timezone.now() - timedelta(days=i)
				date_str = date.strftime('%Y-%m-%d')
				next_date = date + timedelta(days=1)
				
				count = submissions.filter(
					submitted_at__gte=date,
					submitted_at__lt=next_date
				).count()
				
				trend_data.append({
					'date': date_str,
					'count': count
				})
			
			total = sum(item['count'] for item in trend_data)
			average = round(total / days, 2) if days > 0 else 0
			
			resp = {
				'message': '趋势分析成功',
				'code': 0,
				'trend_data': trend_data,
				'summary': {
					'total': total,
					'average_per_day': average,
					'days_analyzed': days
				}
			}
			return HttpResponse(json.dumps(resp, default=str), content_type="application/json")
			
		except Exception as e:
			resp = {'message': str(e), 'code': 5}
			return HttpResponse(json.dumps(resp), content_type="application/json")


@csrf_exempt
def correlation_analysis(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		try:
			received_json_data = json.loads(request.body)
			paper_id = received_json_data.get('paper_id')
			question1_id = received_json_data.get('question1_id')
			question2_id = received_json_data.get('question2_id')
			
			user_name = request.session['user_name']
			is_admin = False
			try:
				from users.models import User
				user = User.objects.get(name=user_name)
				is_admin = user.is_admin()
			except:
				pass
			
			try:
				paper = Paper.objects.get(id=paper_id)
			except Paper.DoesNotExist:
				resp = {'message': '问卷不存在', 'code': 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			
			if not is_admin and paper.creater != user_name:
				resp = {'message': '权限不足', 'code': 3}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			
			try:
				q1 = Question_select.objects.get(id=question1_id, paper=paper)
				q2 = Question_select.objects.get(id=question2_id, paper=paper)
			except Question_select.DoesNotExist:
				resp = {'message': '题目不存在', 'code': 4}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			
			if q1.question_type not in ['rating', 'single'] or q2.question_type not in ['rating', 'single']:
				resp = {'message': '相关性分析只支持评分题和单选题', 'code': 5}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			
			def get_question_values(question):
				options = Option.objects.filter(question=question).order_by('id')
				option_values = {}
				for i, opt in enumerate(options):
					try:
						val = int(opt.text)
					except:
						val = i + 1
					option_values[opt.id] = val
				
				voter_values = defaultdict(list)
				votes = Option_vote.objects.filter(option__question=question)
				for vote in votes:
					if vote.option.id in option_values:
						voter_values[vote.voter].append(option_values[vote.option.id])
				
				return voter_values, option_values
			
			voter_values_q1, _ = get_question_values(q1)
			voter_values_q2, _ = get_question_values(q2)
			
			common_voters = set(voter_values_q1.keys()) & set(voter_values_q2.keys())
			
			if len(common_voters) < 2:
				resp = {'message': '共同回答者数量不足，无法进行相关性分析', 'code': 6}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			
			data_points = []
			for voter in common_voters:
				val1 = sum(voter_values_q1[voter]) / len(voter_values_q1[voter]) if voter_values_q1[voter] else 0
				val2 = sum(voter_values_q2[voter]) / len(voter_values_q2[voter]) if voter_values_q2[voter] else 0
				data_points.append((val1, val2))
			
			def pearson_correlation(x, y):
				n = len(x)
				if n == 0:
					return 0
				
				sum_x = sum(x)
				sum_y = sum(y)
				sum_xy = sum(xi * yi for xi, yi in zip(x, y))
				sum_x2 = sum(xi ** 2 for xi in x)
				sum_y2 = sum(yi ** 2 for yi in y)
				
				numerator = n * sum_xy - sum_x * sum_y
				denominator = ((n * sum_x2 - sum_x ** 2) * (n * sum_y2 - sum_y ** 2)) ** 0.5
				
				if denominator == 0:
					return 0
				
				return numerator / denominator
			
			x_values = [p[0] for p in data_points]
			y_values = [p[1] for p in data_points]
			
			correlation = pearson_correlation(x_values, y_values)
			
			def interpret_correlation(r):
				abs_r = abs(r)
				if abs_r >= 0.9:
					strength = '极强'
				elif abs_r >= 0.7:
					strength = '强'
				elif abs_r >= 0.5:
					strength = '中等'
				elif abs_r >= 0.3:
					strength = '弱'
				else:
					strength = '极弱'
				
				if r > 0:
					direction = '正相关'
				elif r < 0:
					direction = '负相关'
				else:
					direction = '无相关'
				
				return f"{strength}{direction}"
			
			resp = {
				'message': '相关性分析成功',
				'code': 0,
				'result': {
					'question1': {
						'id': q1.id,
						'title': q1.title
					},
					'question2': {
						'id': q2.id,
						'title': q2.title
					},
					'correlation_coefficient': round(correlation, 4),
					'interpretation': interpret_correlation(correlation),
					'sample_size': len(data_points),
					'data_points': [{'x': round(p[0], 2), 'y': round(p[1], 2)} for p in data_points[:100]]
				}
			}
			return HttpResponse(json.dumps(resp, default=str), content_type="application/json")
			
		except Exception as e:
			resp = {'message': str(e), 'code': 5}
			return HttpResponse(json.dumps(resp), content_type="application/json")


@csrf_exempt
def detect_duplicates(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		try:
			from users.models import User
			user_name = request.session['user_name']
			is_admin = False
			try:
				user = User.objects.get(name=user_name)
				is_admin = user.is_admin()
			except:
				pass
			
			received_json_data = json.loads(request.body)
			paper_id = received_json_data.get('paper_id')
			time_window_minutes = received_json_data.get('time_window', 5)
			
			time_window = timedelta(minutes=time_window_minutes)
			
			if is_admin:
				if paper_id:
					papers = Paper.objects.filter(id=paper_id)
				else:
					papers = Paper.objects.all()
			else:
				if paper_id:
					papers = Paper.objects.filter(id=paper_id, creater=user_name)
				else:
					papers = Paper.objects.filter(creater=user_name)
			
			duplicate_groups = []
			total_duplicates = 0
			
			for paper in papers:
				submissions = PaperSubmission.objects.filter(paper=paper).order_by('user', 'submitted_at')
				
				user_submissions = defaultdict(list)
				for sub in submissions:
					user_submissions[sub.user].append(sub)
				
				for user, subs in user_submissions.items():
					if len(subs) < 2:
						continue
					
					for i in range(len(subs)):
						for j in range(i + 1, len(subs)):
							time_diff = subs[j].submitted_at - subs[i].submitted_at
							if time_diff <= time_window:
								subs[i].is_duplicate = True
								subs[j].is_duplicate = True
								subs[i].save()
								subs[j].save()
								
								group = {
									'paper_id': paper.id,
									'paper_title': paper.title,
									'user': user,
									'submissions': [
										{
											'id': subs[i].id,
											'submitted_at': subs[i].submitted_at.strftime('%Y-%m-%d %H:%M:%S') if subs[i].submitted_at else None,
											'ip_address': subs[i].ip_address
										},
										{
											'id': subs[j].id,
											'submitted_at': subs[j].submitted_at.strftime('%Y-%m-%d %H:%M:%S') if subs[j].submitted_at else None,
											'ip_address': subs[j].ip_address
										}
									],
									'time_diff_minutes': round(time_diff.total_seconds() / 60, 2)
								}
								duplicate_groups.append(group)
								total_duplicates += 1
			
			resp = {
				'message': '重复检测完成',
				'code': 0,
				'summary': {
					'total_duplicate_groups': len(duplicate_groups),
					'total_duplicate_submissions': total_duplicates * 2,
					'time_window_minutes': time_window_minutes
				},
				'duplicate_groups': duplicate_groups[:100]
			}
			return HttpResponse(json.dumps(resp, default=str), content_type="application/json")
			
		except Exception as e:
			resp = {'message': str(e), 'code': 5}
			return HttpResponse(json.dumps(resp), content_type="application/json")


@csrf_exempt
@transaction.atomic
def remove_duplicate(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		try:
			from users.models import User
			user_name = request.session['user_name']
			is_admin = False
			try:
				user = User.objects.get(name=user_name)
				is_admin = user.is_admin()
			except:
				pass
			
			received_json_data = json.loads(request.body)
			submission_id = received_json_data.get('submission_id')
			
			try:
				submission = PaperSubmission.objects.get(id=submission_id)
			except PaperSubmission.DoesNotExist:
				resp = {'message': '提交记录不存在', 'code': 2}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			
			if not is_admin and submission.paper.creater != user_name:
				resp = {'message': '权限不足', 'code': 3}
				return HttpResponse(json.dumps(resp), content_type="application/json")
			
			submission.delete()
			
			resp = {
				'message': '删除重复提交成功',
				'code': 0
			}
			return HttpResponse(json.dumps(resp), content_type="application/json")
			
		except Exception as e:
			resp = {'message': str(e), 'code': 5}
			return HttpResponse(json.dumps(resp), content_type="application/json")


@csrf_exempt
def get_flagged_submissions(request):
	if request.method == 'POST':
		if not request.session.get('is_signin'):
			resp = {'message': '请先登录', 'code': 1}
			return HttpResponse(json.dumps(resp), content_type="application/json")
		
		try:
			from users.models import User
			user_name = request.session['user_name']
			is_admin = False
			try:
				user = User.objects.get(name=user_name)
				is_admin = user.is_admin()
			except:
				pass
			
			received_json_data = json.loads(request.body)
			paper_id = received_json_data.get('paper_id')
			
			if is_admin:
				flagged = PaperSubmission.objects.filter(is_duplicate=True)
				if paper_id:
					flagged = flagged.filter(paper_id=paper_id)
			else:
				user_papers = Paper.objects.filter(creater=user_name)
				flagged = PaperSubmission.objects.filter(paper__in=user_papers, is_duplicate=True)
				if paper_id:
					flagged = flagged.filter(paper_id=paper_id)
			
			flagged = flagged.order_by('-submitted_at')[:100]
			
			result = []
			for sub in flagged:
				result.append({
					'id': sub.id,
					'paper_id': sub.paper.id,
					'paper_title': sub.paper.title,
					'user': sub.user,
					'submitted_at': sub.submitted_at.strftime('%Y-%m-%d %H:%M:%S') if sub.submitted_at else None,
					'ip_address': sub.ip_address,
					'is_duplicate': sub.is_duplicate
				})
			
			resp = {
				'message': '获取异常数据成功',
				'code': 0,
				'total_flagged': len(result),
				'flagged_submissions': result
			}
			return HttpResponse(json.dumps(resp, default=str), content_type="application/json")
			
		except Exception as e:
			resp = {'message': str(e), 'code': 5}
			return HttpResponse(json.dumps(resp), content_type="application/json")
