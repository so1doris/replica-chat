import re
from smtplib import SMTPException

from django import forms
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.mail import EmailMessage
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.http import FileResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET, require_http_methods

from .forms import FeedbackForm, MessageForm, RegistrationForm
from .models import Attachment, Message, Post


def timeline():
    return Message.objects.select_related("author", "attachment")


@require_GET
def home(request):
    recent = list(timeline().order_by("-id")[:50])
    return render(request, "chat/home.html", {
        "items": reversed(recent), "cursor": recent[0].pk if recent else 0,
        "posts": Post.objects.order_by("-id")[:3],
    })


@require_http_methods(["GET", "POST"])
def feed(request):
    if request.method == "GET":
        cursor = forms.IntegerField(min_value=0, max_value=2**63-1)
        try:
            after = cursor.clean(request.GET.get("after_id", "0"))
        except forms.ValidationError:
            return JsonResponse({"error": "Некорректный номер сообщения."}, status=400)
        items = list(timeline().filter(id__gt=after).order_by("id")[:100])
        html = render_to_string("chat/items.html", {"items": items}, request=request) if items else ""
        return JsonResponse({"html": html, "cursor": items[-1].id if items else after})
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Для отправки сообщения войдите в аккаунт."}, status=403)
    form = MessageForm(request.POST, request.FILES)
    if not form.is_valid():
        return JsonResponse({"error": " ".join(str(e) for errors in form.errors.values() for e in errors)}, status=400)
    with transaction.atomic():
        item = Message.objects.create(author=request.user, text=form.cleaned_data["text"])
        upload = form.cleaned_data["file"]
        if upload:
            Attachment.objects.create(message=item, file=upload, name=upload.name)
    return JsonResponse({"id": item.pk}, status=201)


@require_GET
def download(request, pk):
    doc = get_object_or_404(Attachment, pk=pk)
    return FileResponse(doc.file.open("rb"), as_attachment=True, filename=doc.name,
                        content_type="application/octet-stream")


@require_http_methods(["GET", "POST"])
def register(request):
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("home")
    return render(request, "chat/form.html", {"form": form, "title": "Регистрация", "submit": "Создать аккаунт"})


@login_required
def profile(request):
    return render(request, "chat/profile.html", {
        "count": Message.objects.filter(author=request.user).count(),
    })


class SearchForm(forms.Form):
    q = forms.CharField(label="Текст", required=False, max_length=200)
    author = forms.CharField(label="Автор сообщения", required=False, max_length=150)
    date = forms.DateField(label="Дата сообщения", required=False, widget=forms.DateInput(attrs={"type": "date"}))


@require_GET
def search(request):
    form = SearchForm(request.GET)
    items, posts = Message.objects.none(), Post.objects.none()
    if form.is_valid():
        data = form.cleaned_data
        items = timeline().filter(text__iregex=re.escape(data["q"]), author__username__iregex=re.escape(data["author"])).order_by("-id")
        if data["date"]:
            items = items.filter(created_at__date=data["date"])
        if data["q"] and not (data["author"] or data["date"]):
            posts = Post.objects.filter(Q(title__iregex=re.escape(data["q"])) | Q(body__iregex=re.escape(data["q"]))).order_by("-id")
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "chat/search.html", {"form": form, "page": Paginator(items, 25).get_page(request.GET.get("page")),
                                               "posts": posts, "query": params.urlencode()})


@require_GET
def journal(request, slug=None):
    post = get_object_or_404(Post, slug=slug) if slug else None
    return render(request, "chat/journal.html", {"post": post, "posts": Post.objects.order_by("-id")})


@require_http_methods(["GET", "POST"])
def feedback(request):
    form = FeedbackForm(request.POST if request.method == "POST" else None,
                        initial={"email": getattr(request.user, "email", "")})
    if request.method == "POST" and form.is_valid():
        record = form.save()
        notification = EmailMessage("Новое обращение в Реплике", record.body,
                                    to=[settings.FEEDBACK_TO], reply_to=[record.email])
        try:
            record.notified = bool(notification.send())
            record.save(update_fields=["notified"])
        except (OSError, SMTPException):
            pass  # Обращение остаётся в панели модератора при недоступной почте.
        messages.success(request, "Обращение сохранено. Модератор увидит его в панели управления.")
        return redirect("feedback")
    return render(request, "chat/form.html", {"form": form, "title": "Обратная связь", "submit": "Отправить обращение"})
