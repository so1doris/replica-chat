from django.db import migrations


def add_articles(apps, schema_editor):
    posts = apps.get_model("chat", "Post")
    posts.objects.get_or_create(slug="start", defaults={"title": "Как устроен общий эфир", "body": "Откройте эфир, чтобы прочитать последние сообщения. После регистрации появится поле для ответа. Поддерживайте беседу с открытой вкладкой — новые реплики появляются автоматически.\n\nПредыдущие разговоры можно найти в архиве по дате, автору или фрагменту текста."})
    posts.objects.get_or_create(slug="documents", defaults={"title": "Документы в переписке", "body": "Нажмите «Прикрепить файл» под полем сообщения. Выберите документ до 5 МБ и нажмите «Отправить». Можно добавить пояснение в поле текста.\n\nВложения видны каждому читателю общего эфира. Ссылка рядом с сообщением скачивает исходный файл."})


class Migration(migrations.Migration):
    dependencies = [("chat", "0001_initial")]
    operations = [migrations.RunPython(add_articles, migrations.RunPython.noop)]
