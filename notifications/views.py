from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render


@login_required
def notification_list(request):
    notifications = request.user.notifications.all()
    if request.GET.get('read') == 'all':
        notifications.update(is_read=True)
    return render(request, 'notifications/list.html', {'notifications': notifications})


@login_required
def mark_read(request, pk):
    notification = get_object_or_404(request.user.notifications, pk=pk)
    notification.is_read = True
    notification.save(update_fields=['is_read'])
    return redirect(notification.link or 'notification_list')
