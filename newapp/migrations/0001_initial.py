from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(name='Jobs', fields=[('id', models.AutoField(db_column='Id', primary_key=True, serialize=False)), ('descar', models.CharField(blank=True, db_column='DescAr', max_length=50, null=True)), ('descen', models.CharField(blank=True, db_column='DescEn', max_length=50, null=True))], options={'db_table': 'Jobs', 'managed': True}),
        migrations.CreateModel(name='EmployeeData', fields=[('id', models.AutoField(db_column='Id', primary_key=True, serialize=False)), ('fullname', models.CharField(blank=True, db_column='FullName', max_length=50, null=True)), ('birthdate', models.DateTimeField(blank=True, db_column='Birthdate', null=True)), ('salary', models.DecimalField(blank=True, db_column='Salary', max_digits=18, decimal_places=0, null=True)), ('jobid', models.ForeignKey(blank=True, db_column='JobId', null=True, on_delete=django.db.models.deletion.PROTECT, to='newapp.jobs'))], options={'db_table': 'EmployeeData', 'managed': True}),
    ]
