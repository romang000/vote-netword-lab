from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="State",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=255, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name="County",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=255)),
                ("state", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="counties", to="results.state")),
            ],
            options={
                "unique_together": {("state", "name")},
            },
        ),
        migrations.CreateModel(
            name="CountyVote",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("current_votes", models.BigIntegerField(blank=True, null=True)),
                ("total_votes", models.BigIntegerField(blank=True, null=True)),
                ("percent", models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True)),
                ("county", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="votes", to="results.county")),
            ],
        ),
    ]
