from django.db import migrations, models


def copy_writer_names(apps, schema_editor):
    Post = apps.get_model("blog", "Post")
    User = apps.get_model("auth", "User")
    names = {}
    for post in Post.objects.all():
        if post.writer:
            continue
        if post.author_id not in names:
            user = User.objects.get(pk=post.author_id)
            names[post.author_id] = f"{user.first_name} {user.last_name}".strip() or user.username
        post.writer = names[post.author_id]
        post.save(update_fields=["writer"])


class Migration(migrations.Migration):
    dependencies = [
        ("blog", "0003_category_position_and_sections"),
    ]

    operations = [
        migrations.AddField(
            model_name="post",
            name="writer",
            field=models.CharField(blank=True, max_length=160, verbose_name="Writer"),
        ),
        migrations.AlterField(
            model_name="post",
            name="author",
            field=models.ForeignKey(
                on_delete=models.deletion.PROTECT,
                related_name="posts",
                to="auth.user",
                verbose_name="Posted by",
            ),
        ),
        migrations.RunPython(copy_writer_names, migrations.RunPython.noop),
    ]
