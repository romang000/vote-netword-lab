from django.db.models import Sum, Avg, Count
from django.shortcuts import render, get_object_or_404, redirect

from .models import State, County, CountyVote
from .forms import CountyForm


def dashboard(request):
    counties_qs = CountyVote.objects.select_related("county", "county__state").all().order_by("-current_votes")[:200]

    states_agg = list(
        CountyVote.objects.values("county__state__name")
        .annotate(counties=Count("county", distinct=True), total_current=Sum("current_votes"), total_votes=Sum("total_votes"), avg_percent=Avg("percent"))
    )

    state_totals = {s["county__state__name"]: (s["total_current"] or 0) for s in states_agg}

    counties_rows = []
    for c in counties_qs:
        total_in_state = state_totals.get(c.county.state.name) or 0
        pct_of_state = None
        try:
            if total_in_state and c.current_votes is not None:
                pct_of_state = round((c.current_votes / total_in_state) * 100, 2)
        except Exception:
            pct_of_state = None

        counties_rows.append(
            {
                "Штат": c.county.state.name,
                "Округ": c.county.name,
                "Текущие голоса": c.current_votes,
                "Всего голосов": c.total_votes,
                "Процент": float(c.percent) if c.percent is not None else None,
                "Доля в штате (%)": pct_of_state,
            }
        )

    counties_simple_rows = [{"Штат": c.county.state.name, "Округ": c.county.name} for c in counties_qs]

    votes_rows = [
        {
            "Штат": c.county.state.name,
            "Округ": c.county.name,
            "Текущие голоса": c.current_votes,
            "Всего голосов": c.total_votes,
            "Процент": float(c.percent) if c.percent is not None else None,
        }
        for c in counties_qs
    ]

    stats_counts = {
        "Штатов": State.objects.count(),
        "Округов": County.objects.count(),
        "Записей голосов": CountyVote.objects.count(),
    }

    top_counties_by_current_rows = [
        {"Округ": c.county.name, "Штат": c.county.state.name, "Текущие голоса": c.current_votes}
        for c in CountyVote.objects.select_related("county", "county__state").order_by("-current_votes")[:10]
    ]

    states_summary_rows = [
        {
            "Штат": s["county__state__name"],
            "Кол-во округов": s["counties"],
            "Сумма текущих голосов": s["total_current"],
            "Сумма голосов": s["total_votes"],
            "Средний процент": round(s["avg_percent"], 2) if s["avg_percent"] is not None else None,
        }
        for s in sorted(states_agg, key=lambda x: (x["total_current"] or 0), reverse=True)[:20]
    ]

    context = {
        "stats_counts": stats_counts,
        "top_counties_by_current_rows": top_counties_by_current_rows,
        "states_summary_rows": states_summary_rows,

        "counties_rows": counties_rows,
        "top_states_by_turnout_rows": [],
        "bottom_states_by_turnout_rows": [],
        "percent_distribution_rows": [],
        "counties_missing_rows": [],
        "counties_simple_rows": counties_simple_rows,
        "votes_rows": votes_rows,
    }
    states_turnout = []
    for s in states_agg:
        total_current = s.get("total_current") or 0
        total_votes = s.get("total_votes") or 0
        turnout = None
        try:
            if total_votes:
                turnout = round((total_current / total_votes) * 100, 2)
        except Exception:
            turnout = None

        states_turnout.append({"state": s.get("county__state__name"), "turnout": turnout, "total_current": total_current, "total_votes": total_votes})

    states_turnout_sorted = sorted(states_turnout, key=lambda x: (x["turnout"] is None, -(x["turnout"] or 0)))
    context["top_states_by_turnout_rows"] = [
        {"Штат": s["state"], "Явка (%)": s["turnout"], "Сумма текущих голосов": s["total_current"]} for s in states_turnout_sorted[:10]
    ]
    context["bottom_states_by_turnout_rows"] = [
        {"Штат": s["state"], "Явка (%)": s["turnout"], "Сумма текущих голосов": s["total_current"]} for s in sorted(states_turnout, key=lambda x: (x["turnout"] is None, x["turnout"] or 0))[:10]
    ]

    # распределение percent по диапазонам 0-10,10-20,...,90-100
    percents = list(CountyVote.objects.values_list("percent", flat=True))
    buckets = [(i, i + 10) for i in range(0, 100, 10)]
    dist = []
    for lo, hi in buckets:
        cnt = 0
        for p in percents:
            try:
                if p is None:
                    continue
                pv = float(p)
                if pv >= lo and (pv < hi or (hi == 100 and pv <= hi)):
                    cnt += 1
            except Exception:
                continue
        label = f"{lo}-{hi}%"
        dist.append({"Диапазон": label, "Кол-во округов": cnt})

    context["percent_distribution_rows"] = dist

    # округа с отсутствующим percent или total_votes
    missing_qs = CountyVote.objects.filter(percent__isnull=True) | CountyVote.objects.filter(total_votes__isnull=True)
    context["counties_missing_rows"] = [
        {"Штат": c.county.state.name, "Округ": c.county.name, "Текущие голоса": c.current_votes, "Всего голосов": c.total_votes}
        for c in missing_qs.select_related("county", "county__state")[:100]
    ]

    return render(request, "results/dashboard.jinja2", context)


def county_list(request):
    qs = County.objects.select_related("state").order_by("state__name", "name")
    rows = [{"Штат": c.state.name, "Округ": c.name, "id": c.pk} for c in qs]
    return render(request, "results/county_list.jinja2", {"rows": rows})


def county_create(request):
    if request.method == "POST":
        form = CountyForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("county_list")
    else:
        form = CountyForm()
    return render(request, "results/county_form.jinja2", {"form": form, "action": "Добавить"})


def county_update(request, pk):
    obj = get_object_or_404(County, pk=pk)
    if request.method == "POST":
        form = CountyForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return redirect("county_list")
    else:
        form = CountyForm(instance=obj)
    return render(request, "results/county_form.jinja2", {"form": form, "action": "Редактировать"})


def county_delete(request, pk):
    obj = get_object_or_404(County, pk=pk)
    if request.method == "POST":
        obj.delete()
        return redirect("county_list")
    return render(request, "results/county_confirm_delete.jinja2", {"obj": obj})
