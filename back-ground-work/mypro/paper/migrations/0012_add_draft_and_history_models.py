# Generated manually to create PaperDraft and UserAnswerHistory models
from django.db import migrations, models
import json

class Migration(migrations.Migration):

    dependencies = [
        ('paper', '0011_add_new_fields_and_templates'),
    ]

    operations = [
        migrations.CreateModel(
            name='PaperDraft',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('paper_id', models.IntegerField(blank=True, null=True)),
                ('user', models.CharField(max_length=128)),
                ('title', models.CharField(default='未命名问卷', max_length=128)),
                ('questions_data', models.TextField(default='[]')),
                ('created_at', models.DateTimeField(auto_now_add=True, null=True, blank=True)),
                ('updated_at', models.DateTimeField(auto_now=True, null=True, blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='UserAnswerHistory',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('user', models.CharField(max_length=128)),
                ('question_title', models.CharField(max_length=256)),
                ('question_type', models.CharField(max_length=32)),
                ('answer', models.TextField()),
                ('paper_id', models.IntegerField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True, null=True, blank=True)),
            ],
        ),
    ]
