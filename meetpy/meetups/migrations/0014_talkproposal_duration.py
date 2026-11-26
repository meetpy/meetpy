from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('meetups', '0013_talkproposal_suspected_spam'),
    ]

    operations = [
        migrations.AddField(
            model_name='talkproposal',
            name='duration',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
    ]
