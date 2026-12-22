from django.db import migrations


def create_group(apps, schema_editor):
    apps.get_model("auth", "Group").objects.get_or_create(name="Owner")


class Migration(migrations.Migration):
    dependencies = [("inventory", "0001_initial"), ("auth", "0001_initial")]
    # Reverse does nothing, so undoing never removes real Owners.
    operations = [migrations.RunPython(create_group, migrations.RunPython.noop)]
