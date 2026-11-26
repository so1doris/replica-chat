from django.conf import settings
from django.db import models


class Message(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Автор")
    text = models.TextField("Текст", max_length=3000, blank=True)
    created_at = models.DateTimeField("Отправлено", auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = "сообщение"
        verbose_name_plural = "сообщения"

    def __str__(self):
        return self.text[:60] or "Сообщение с вложением"


class Attachment(models.Model):
    message = models.OneToOneField(Message, related_name="attachment", on_delete=models.CASCADE)
    file = models.FileField("Файл", upload_to="documents/%Y/%m/")
    name = models.CharField("Имя файла", max_length=200)

    class Meta:
        verbose_name = "вложение"
        verbose_name_plural = "вложения"


class Post(models.Model):
    title = models.CharField("Заголовок", max_length=160)
    slug = models.SlugField("Адрес", unique=True)
    body = models.TextField("Текст")
    created_at = models.DateTimeField("Опубликовано", auto_now_add=True)

    class Meta:
        verbose_name = "публикация"
        verbose_name_plural = "публикации"

    def __str__(self):
        return self.title


class Feedback(models.Model):
    email = models.EmailField("Обратный адрес")
    body = models.TextField("Обращение", max_length=3000)
    created_at = models.DateTimeField("Получено", auto_now_add=True)
    notified = models.BooleanField("Передано почтовой системе", default=False)

    class Meta:
        verbose_name = "обращение"
        verbose_name_plural = "обращения"
