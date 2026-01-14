from django.db import models

class State(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name


class County(models.Model):
    name = models.CharField(max_length=255)
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name="counties")

    class Meta:
        unique_together = ("state", "name")

    def __str__(self):
        return f"{self.name}, {self.state.name}"


class CountyVote(models.Model):
    county = models.ForeignKey(County, on_delete=models.CASCADE, related_name="votes")
    current_votes = models.BigIntegerField(null=True, blank=True)
    total_votes = models.BigIntegerField(null=True, blank=True)
    percent = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return f"Votes for {self.county.name}, {self.county.state.name}"
