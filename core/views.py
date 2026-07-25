import json

from django.contrib.auth.hashers import make_password, check_password
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .models import Organization, OrgAdmin, RespondentUser, Question, Submission, Setting


def index_view(request):
    return render(request, 'core/index.html')


# ---------------- helpers ----------------

def ok(data=None):
    payload = {'ok': True}
    if data:
        payload.update(data)
    return JsonResponse(payload, json_dumps_params={'ensure_ascii': False})


def fail(message, status=400):
    return JsonResponse({'ok': False, 'error': message}, status=status, json_dumps_params={'ensure_ascii': False})


def body(request):
    try:
        return json.loads(request.body or b'{}')
    except (json.JSONDecodeError, TypeError):
        return {}


def require_login(request):
    return request.session.get('user_id') is not None


def require_org_admin(request):
    return request.session.get('admin_id') is not None


def require_super_admin(request):
    return bool(request.session.get('is_super_admin'))


def get_super_admin_hash():
    row, _ = Setting.objects.get_or_create(name='super_admin_password_hash', defaults={'value': make_password('super1404')})
    return row.value


# ---------------- session ----------------

@require_GET
def session_view(request):
    resp = {'user': None, 'orgAdmin': None, 'isSuperAdmin': bool(request.session.get('is_super_admin'))}
    if request.session.get('user_id'):
        resp['user'] = {
            'username': request.session['username'],
            'displayName': request.session['display_name'],
            'orgName': request.session['user_org_name'],
        }
    if request.session.get('admin_id'):
        resp['orgAdmin'] = {
            'username': request.session['admin_username'],
            'displayName': request.session['admin_display_name'],
            'orgName': request.session['admin_org_name'],
        }
    return ok(resp)


# ---------------- respondent (fill form) ----------------

@csrf_exempt
@require_POST
def login_view(request):
    d = body(request)
    try:
        user = RespondentUser.objects.select_related('org').get(username=d.get('username', ''))
    except RespondentUser.DoesNotExist:
        return fail('نام کاربری یا رمز عبور اشتباه است', 401)
    if not check_password(d.get('password', ''), user.password_hash):
        return fail('نام کاربری یا رمز عبور اشتباه است', 401)
    request.session['user_id'] = user.id
    request.session['user_org_id'] = user.org_id
    request.session['username'] = user.username
    request.session['display_name'] = user.display_name
    request.session['user_org_name'] = user.org.name
    return ok({'user': {'username': user.username, 'displayName': user.display_name, 'orgName': user.org.name}})


@csrf_exempt
@require_POST
def logout_view(request):
    for k in ('user_id', 'user_org_id', 'username', 'display_name', 'user_org_name'):
        request.session.pop(k, None)
    return ok()


@require_GET
def questions_view(request):
    if not require_login(request):
        return fail('login required', 401)
    qs = Question.objects.filter(org_id=request.session['user_org_id']).order_by('sort_order', 'id')
    return ok({'questions': [{'id': q.id, 'text': q.text} for q in qs]})


@require_GET
def my_submission_view(request):
    if not require_login(request):
        return fail('login required', 401)
    date = request.GET.get('date', '')
    try:
        sub = Submission.objects.get(user_id=request.session['user_id'], submission_date=date)
    except Submission.DoesNotExist:
        return ok({'submission': None})
    return ok({'submission': {'answers': sub.answers, 'updatedAt': sub.updated_at.isoformat()}})


@csrf_exempt
@require_POST
def submit_view(request):
    if not require_login(request):
        return fail('login required', 401)
    d = body(request)
    date = d.get('date', '')
    if not date:
        return fail('تاریخ الزامی است')
    answers = d.get('answers', {})
    Submission.objects.update_or_create(
        user_id=request.session['user_id'],
        submission_date=date,
        defaults={'answers': answers},
    )
    return ok()


# ---------------- org admin (own org only) ----------------

@csrf_exempt
@require_POST
def admin_login_view(request):
    d = body(request)
    try:
        admin = OrgAdmin.objects.select_related('org').get(username=d.get('username', ''))
    except OrgAdmin.DoesNotExist:
        return fail('نام کاربری یا رمز عبور اشتباه است', 401)
    if not check_password(d.get('password', ''), admin.password_hash):
        return fail('نام کاربری یا رمز عبور اشتباه است', 401)
    request.session['admin_id'] = admin.id
    request.session['admin_org_id'] = admin.org_id
    request.session['admin_username'] = admin.username
    request.session['admin_display_name'] = admin.display_name
    request.session['admin_org_name'] = admin.org.name
    return ok({'orgAdmin': {'username': admin.username, 'displayName': admin.display_name, 'orgName': admin.org.name}})


@csrf_exempt
@require_POST
def admin_logout_view(request):
    for k in ('admin_id', 'admin_org_id', 'admin_username', 'admin_display_name', 'admin_org_name'):
        request.session.pop(k, None)
    return ok()


@require_GET
def admin_report_view(request):
    if not require_org_admin(request):
        return fail('org admin login required', 401)
    date = request.GET.get('date', '')
    org_id = request.session['admin_org_id']
    users = RespondentUser.objects.filter(org_id=org_id).order_by('id')
    result = []
    for u in users:
        sub = Submission.objects.filter(user_id=u.id, submission_date=date).first()
        result.append({
            'username': u.username,
            'displayName': u.display_name,
            'submission': {'answers': sub.answers, 'updatedAt': sub.updated_at.isoformat()} if sub else None,
        })
    return ok({'report': result})


@require_GET
def admin_config_view(request):
    if not require_org_admin(request):
        return fail('org admin login required', 401)
    org_id = request.session['admin_org_id']
    users = RespondentUser.objects.filter(org_id=org_id).order_by('id')
    questions = Question.objects.filter(org_id=org_id).order_by('sort_order', 'id')
    return ok({
        'users': [{'id': u.id, 'username': u.username, 'display_name': u.display_name} for u in users],
        'questions': [{'id': q.id, 'text': q.text} for q in questions],
        'orgName': request.session['admin_org_name'],
    })


@csrf_exempt
@require_POST
def admin_save_config_view(request):
    if not require_org_admin(request):
        return fail('org admin login required', 401)
    org_id = request.session['admin_org_id']
    d = body(request)

    try:
        with transaction.atomic():
            keep_ids = []
            for u in d.get('users', []):
                username = (u.get('username') or '').strip()
                display_name = (u.get('displayName') or '').strip()
                password = u.get('password') or ''
                if not username or not display_name:
                    continue
                uid = u.get('id')
                if uid:
                    try:
                        row = RespondentUser.objects.get(id=uid, org_id=org_id)
                    except RespondentUser.DoesNotExist:
                        continue
                    row.username = username
                    row.display_name = display_name
                    if password:
                        row.password_hash = make_password(password)
                    row.save()
                    keep_ids.append(row.id)
                else:
                    row = RespondentUser.objects.create(
                        org_id=org_id, username=username, display_name=display_name,
                        password_hash=make_password(password or '1234'),
                    )
                    keep_ids.append(row.id)
            RespondentUser.objects.filter(org_id=org_id).exclude(id__in=keep_ids).delete()

            keep_qids = []
            for i, q in enumerate(d.get('questions', [])):
                text = (q.get('text') or '').strip()
                if not text:
                    continue
                qid = q.get('id')
                if qid:
                    try:
                        row = Question.objects.get(id=qid, org_id=org_id)
                    except Question.DoesNotExist:
                        continue
                    row.text = text
                    row.sort_order = i
                    row.save()
                    keep_qids.append(row.id)
                else:
                    row = Question.objects.create(org_id=org_id, text=text, sort_order=i)
                    keep_qids.append(row.id)
            Question.objects.filter(org_id=org_id).exclude(id__in=keep_qids).delete()
    except Exception as e:
        return fail(f'خطا در ذخیره تنظیمات: {e}', 500)

    return ok()


@csrf_exempt
@require_POST
def admin_change_password_view(request):
    if not require_org_admin(request):
        return fail('org admin login required', 401)
    d = body(request)
    admin = OrgAdmin.objects.get(id=request.session['admin_id'])
    if not check_password(d.get('currentPassword', ''), admin.password_hash):
        return fail('رمز فعلی اشتباه است', 401)
    new = d.get('newPassword', '')
    if len(new) < 4:
        return fail('رمز جدید باید حداقل ۴ کاراکتر باشد')
    admin.password_hash = make_password(new)
    admin.save()
    return ok()


# ---------------- super admin ----------------

@csrf_exempt
@require_POST
def super_login_view(request):
    d = body(request)
    if not check_password(d.get('password', ''), get_super_admin_hash()):
        return fail('رمز اشتباه است', 401)
    request.session['is_super_admin'] = True
    return ok()


@csrf_exempt
@require_POST
def super_logout_view(request):
    request.session.pop('is_super_admin', None)
    return ok()


@require_GET
def super_list_admins_view(request):
    if not require_super_admin(request):
        return fail('super admin login required', 401)
    admins = OrgAdmin.objects.select_related('org').order_by('id')
    return ok({'admins': [
        {'id': a.id, 'username': a.username, 'display_name': a.display_name, 'org_id': a.org_id, 'org_name': a.org.name}
        for a in admins
    ]})


@csrf_exempt
@require_POST
def super_create_admin_view(request):
    if not require_super_admin(request):
        return fail('super admin login required', 401)
    d = body(request)
    org_name = (d.get('orgName') or '').strip()
    username = (d.get('username') or '').strip()
    display_name = (d.get('displayName') or '').strip()
    password = d.get('password') or ''
    if not (org_name and username and display_name and password):
        return fail('همه فیلدها الزامی است')
    if OrgAdmin.objects.filter(username=username).exists():
        return fail('این نام کاربری قبلاً استفاده شده است')
    with transaction.atomic():
        org = Organization.objects.create(name=org_name)
        OrgAdmin.objects.create(org=org, username=username, display_name=display_name, password_hash=make_password(password))
    return ok()


@csrf_exempt
@require_POST
def super_update_admin_view(request):
    if not require_super_admin(request):
        return fail('super admin login required', 401)
    d = body(request)
    admin_id = d.get('id')
    if not admin_id:
        return fail('شناسه نامعتبر')
    org_name = (d.get('orgName') or '').strip()
    username = (d.get('username') or '').strip()
    display_name = (d.get('displayName') or '').strip()
    password = d.get('password') or ''
    if not (org_name and username and display_name):
        return fail('فیلدهای الزامی خالی هستند')
    try:
        admin = OrgAdmin.objects.get(id=admin_id)
    except OrgAdmin.DoesNotExist:
        return fail('ادمین یافت نشد', 404)
    if OrgAdmin.objects.filter(username=username).exclude(id=admin_id).exists():
        return fail('این نام کاربری قبلاً استفاده شده است')

    admin.org.name = org_name
    admin.org.save()
    admin.username = username
    admin.display_name = display_name
    if password:
        admin.password_hash = make_password(password)
    admin.save()
    return ok()


@csrf_exempt
@require_POST
def super_delete_admin_view(request):
    if not require_super_admin(request):
        return fail('super admin login required', 401)
    d = body(request)
    admin_id = d.get('id')
    if not admin_id:
        return fail('شناسه نامعتبر')
    try:
        admin = OrgAdmin.objects.get(id=admin_id)
    except OrgAdmin.DoesNotExist:
        return fail('ادمین یافت نشد', 404)
    admin.org.delete()  # cascades: org_admins, users, questions, submissions
    return ok()


@require_GET
def super_list_users_view(request):
    if not require_super_admin(request):
        return fail('super admin login required', 401)
    users = RespondentUser.objects.select_related('org').order_by('org__name', 'id')
    return ok({'users': [
        {'id': u.id, 'username': u.username, 'display_name': u.display_name, 'org_name': u.org.name}
        for u in users
    ]})


@require_GET
def super_user_submission_view(request):
    if not require_super_admin(request):
        return fail('super admin login required', 401)
    user_id = request.GET.get('user_id', '')
    date = request.GET.get('date', '')
    try:
        user = RespondentUser.objects.select_related('org').get(id=user_id)
    except (RespondentUser.DoesNotExist, ValueError):
        return fail('کاربر یافت نشد', 404)
    questions = Question.objects.filter(org_id=user.org_id).order_by('sort_order', 'id')
    sub = Submission.objects.filter(user_id=user.id, submission_date=date).first()
    return ok({
        'displayName': user.display_name,
        'orgName': user.org.name,
        'questions': [{'id': q.id, 'text': q.text} for q in questions],
        'submission': {'answers': sub.answers, 'updatedAt': sub.updated_at.isoformat()} if sub else None,
    })


@csrf_exempt
@require_POST
def super_change_password_view(request):
    if not require_super_admin(request):
        return fail('super admin login required', 401)
    d = body(request)
    row = Setting.objects.get(name='super_admin_password_hash')
    if not check_password(d.get('currentPassword', ''), row.value):
        return fail('رمز فعلی اشتباه است', 401)
    new = d.get('newPassword', '')
    if len(new) < 4:
        return fail('رمز جدید باید حداقل ۴ کاراکتر باشد')
    row.value = make_password(new)
    row.save()
    return ok()
