from django.contrib import admin
from .models import State, County, CountyVote


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(County)
class CountyAdmin(admin.ModelAdmin):
    list_display = ("name", "state")
    search_fields = ("name", "state__name")
    list_filter = ("state",)


@admin.register(CountyVote)
class CountyVoteAdmin(admin.ModelAdmin):
    list_display = ("county", "current_votes", "total_votes", "percent")
    search_fields = ("county__name", "county__state__name")
    list_filter = ("county__state",)
