from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from chat import views

urlpatterns = [
    path("", views.home, name="home"), path("messages/", views.feed, name="feed"),
    path("files/<int:pk>/", views.download, name="download"),
    path("register/", views.register, name="register"),
    path("login/", auth.LoginView.as_view(template_name="chat/form.html", extra_context={"title": "Вход", "submit": "Войти"}), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"), path("profile/", views.profile, name="profile"),
    path("search/", views.search, name="search"), path("feedback/", views.feedback, name="feedback"),
    path("blog/", views.journal, name="blog"), path("blog/<slug:slug>/", views.journal, name="post"),
    path("admin/", admin.site.urls),
]
