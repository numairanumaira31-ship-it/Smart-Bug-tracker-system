from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.shortcuts import redirect

from .models import Bug, Comment


@login_required
def dashboard(request):
    total_bugs = Bug.objects.count()
    open_bugs = Bug.objects.filter(status='open').count()
    inprogress_bugs = Bug.objects.filter(status='in_progress').count()
    closed_bugs = Bug.objects.filter(status='closed').count()
    high_priority_bugs = Bug.objects.filter(priority='high').count()
    active_bugs = Bug.objects.exclude(status='closed')
    high_priority_active = active_bugs.filter(priority='high').count()
    unassigned_active = active_bugs.filter(assigned_to__isnull=True).count()
    stale_cutoff = timezone.now() - timedelta(days=7)
    stale_active = active_bugs.filter(updated_at__lte=stale_cutoff)
    stale_count = stale_active.count()
    new_this_week = Bug.objects.filter(
        created_at__gte=timezone.now() - timedelta(days=7)
    ).count()

    smart_insights = []
    if high_priority_active:
        smart_insights.append({
            'tone': 'urgent',
            'eyebrow': 'Priority risk',
            'title': f'{high_priority_active} high-priority issue(s) still active',
            'detail': 'Review the highest-impact work before taking on lower-priority fixes.',
            'url': '/bugs/?priority=high',
        })
    if unassigned_active:
        smart_insights.append({
            'tone': 'warning',
            'eyebrow': 'Team workload',
            'title': f'{unassigned_active} active issue(s) need an owner',
            'detail': 'Assigning a teammate makes the next action and responsibility clear.',
            'url': '/bugs/?status=open',
        })
    if stale_count:
        smart_insights.append({
            'tone': 'warning',
            'eyebrow': 'Needs a look',
            'title': f'{stale_count} issue(s) have not changed in 7 days',
            'detail': 'A quick status check can uncover blocked work or close resolved issues.',
            'url': '/bugs/?status=open',
        })
    if not smart_insights:
        smart_insights.append({
            'tone': 'positive',
            'eyebrow': 'Queue health',
            'title': 'No urgent triage signals right now',
            'detail': 'The active queue has no high-priority, unassigned, or aging issues.',
            'url': '/bugs/',
        })

    status_distribution = [
        {'label': 'Open', 'value': open_bugs},
        {'label': 'In Progress', 'value': inprogress_bugs},
        {'label': 'Closed', 'value': closed_bugs},
    ]
    priority_distribution = [
        {'label': 'Low', 'value': Bug.objects.filter(priority='low').count()},
        {'label': 'Medium', 'value': Bug.objects.filter(priority='medium').count()},
        {'label': 'High', 'value': Bug.objects.filter(priority='high').count()},
    ]
    recent_bugs = Bug.objects.select_related('reported_by', 'assigned_to').order_by('-created_at')[:5]

    context = {
        'total_bugs': total_bugs,
        'open_bugs': open_bugs,
        'inprogress_bugs': inprogress_bugs,
        'closed_bugs': closed_bugs,
        'high_priority_bugs': high_priority_bugs,
        'active_bugs': active_bugs.count(),
        'unassigned_active': unassigned_active,
        'stale_count': stale_count,
        'new_this_week': new_this_week,
        'smart_insights': smart_insights,
        'status_distribution': status_distribution,
        'priority_distribution': priority_distribution,
        'recent_bugs': recent_bugs,
    }
    return render(request, 'bugs/dashboard.html', context)


def bug_list(request):
    if request.method == 'POST':
        title = (request.POST.get('title') or '').strip()
        description = request.POST.get('description') or ''
        priority = (request.POST.get('priority') or 'medium').lower()
        assigned_to_id = request.POST.get('assigned_to')

        if title:
            Bug.objects.create(
                title=title,
                description=description,
                priority=priority,
                status='open',
                reported_by=request.user if request.user.is_authenticated else None,
                assigned_to=User.objects.filter(id=assigned_to_id).first() if assigned_to_id else None,
            )
        return redirect('bug_list')

    queryset = Bug.objects.select_related('reported_by', 'assigned_to').order_by('-created_at')

    status_filter = request.GET.get('status')
    priority_filter = request.GET.get('priority')
    search_query = (request.GET.get('search') or '').strip()

    if status_filter:
        queryset = queryset.filter(status=status_filter)
    if priority_filter:
        queryset = queryset.filter(priority=priority_filter)
    if search_query:
        queryset = queryset.filter(
            Q(title__icontains=search_query) | Q(description__icontains=search_query)
        )

    users = User.objects.all().order_by('username')
    context = {
        'bugs': queryset,
        'users': users,
        'status_filter': status_filter or '',
        'priority_filter': priority_filter or '',
        'search_query': search_query,
    }
    return render(request, 'bugs/bug_list.html', context)


@login_required
def bug_detail(request, bug_id):
    bug = get_object_or_404(Bug.objects.select_related('reported_by', 'assigned_to'), id=bug_id)

    if request.method == 'POST':
        comment_text = (request.POST.get('comment') or '').strip()
        if comment_text:
            Comment.objects.create(
                bug=bug,
                user=request.user,
                comment=comment_text,
            )
        return redirect('bug_detail', bug_id=bug.id)

    comments = bug.comments.select_related('user').order_by('created_at')
    return render(request, 'bugs/bug_detail.html', {'bug': bug, 'comments': comments})


@login_required
def update_bug_status(request, bug_id, status):
    bug = get_object_or_404(Bug, id=bug_id)
    valid_statuses = {'open', 'in_progress', 'closed'}
    if status in valid_statuses:
        bug.status = status
        bug.save()
    return redirect('bug_detail', bug_id=bug.id)


@login_required
def delete_bug(request, bug_id):
    bug = get_object_or_404(Bug, id=bug_id)
    if request.user == bug.reported_by or request.user.is_superuser:
        bug.delete()
    return redirect('bug_list')

from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login
from django.shortcuts import render, redirect
from django.contrib import messages

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully.')
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'bugs/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'bugs/login.html', {'form': form})




def logout_view(request):
    logout(request)
    return redirect('login')
def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user)
            return redirect('/dashboard/')
        else:
            return render(request, 'bugs/register.html', {'error': 'Username already exists!'})
    return render(request, 'bugs/register.html')