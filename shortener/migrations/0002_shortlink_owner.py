# Generated for spec 002-user-auth: ShortLink.owner (nullable FK to AUTH_USER_MODEL).

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("shortener", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="shortlink",
            name="owner",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="short_links",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]
