from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('bugs', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='bug',
            name='status',
            field=models.CharField(
                choices=[('open', 'Open'), ('in_progress', 'In Progress'), ('closed', 'Closed')],
                default='open',
                max_length=20,
            ),
        ),
    ]