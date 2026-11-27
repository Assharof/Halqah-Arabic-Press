from django.db import migrations, models
from django.utils.text import slugify


SECTIONS = (
    ("أخبار", 1, "أخبار الحلقة وطلابها في جامعة إبادان."),
    ("افتتاحية", 2, "مقالات الرأي والافتتاحيات."),
    ("ملفات", 3, "موضوعات موسّعة وملفات."),
    ("سياسة", 4, "مقالات السياسة وشؤون الجامعة."),
    ("شعر", 5, "نصوص شعرية وكتابات أدبية."),
    ("صحة", 6, "مقالات الصحة والعافية."),
)


def create_sections(apps, schema_editor):
    Category = apps.get_model("blog", "Category")
    for name, position, description in SECTIONS:
        slug = slugify(name, allow_unicode=True)
        category, created = Category.objects.get_or_create(
            slug=slug,
            defaults={"name": name, "description": description, "position": position},
        )
        category.position = position
        if created or not category.description:
            category.description = description
        category.save(update_fields=["position", "description"])


def remove_sections(apps, schema_editor):
    Category = apps.get_model("blog", "Category")
    Category.objects.filter(name__in=["افتتاحية", "ملفات", "سياسة", "شعر", "صحة"]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("blog", "0002_storedfile_alter_category_options_alter_post_options_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="category",
            name="position",
            field=models.PositiveSmallIntegerField(default=0, verbose_name="Order"),
        ),
        migrations.AlterModelOptions(
            name="category",
            options={
                "ordering": ["position", "name"],
                "verbose_name": "Category",
                "verbose_name_plural": "Categories",
            },
        ),
        migrations.RunPython(create_sections, remove_sections),
    ]
