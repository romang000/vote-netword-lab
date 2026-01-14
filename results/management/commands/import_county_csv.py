import csv

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from results.models import State, County, CountyVote


class Command(BaseCommand):
    help = "Import governors_county CSV into normalized models"

    def add_arguments(self, parser):
        parser.add_argument("--path", required=True, help="Path to CSV file")
        parser.add_argument("--limit", type=int, default=0, help="Limit rows (0 = no limit)")

    @transaction.atomic
    def handle(self, *args, **opts):
        path = opts["path"]
        limit = opts["limit"]

        try:
            f = open(path, "r", encoding="utf-8", newline="")
        except FileNotFoundError:
            raise CommandError(f"CSV not found: {path}")

        reader = csv.DictReader(f)
        processed = 0
        created = 0
        updated = 0

        state_cache = {}
        county_cache = {}

        for row in reader:
            processed += 1
            if limit and processed > limit:
                break

            state = (row.get("state") or "").strip()
            county = (row.get("county") or "").strip()
            if not state or not county:
                continue

            def to_int(v):
                try:
                    return int(float(v))
                except Exception:
                    return None

            def to_decimal(v):
                try:
                    return None if v == "" else float(v)
                except Exception:
                    return None

            current_votes = to_int(row.get("current_votes"))
            total_votes = to_int(row.get("total_votes"))
            percent = to_decimal(row.get("percent"))

            # state
            st = state_cache.get(state)
            if st is None:
                st, _ = State.objects.get_or_create(name=state)
                state_cache[state] = st

            # county
            county_key = (state, county)
            cnt = county_cache.get(county_key)
            if cnt is None:
                cnt, _ = County.objects.get_or_create(name=county, state=st)
                county_cache[county_key] = cnt

            # vote
            vote_obj, vote_created = CountyVote.objects.update_or_create(
                county=cnt,
                defaults={
                    "current_votes": current_votes,
                    "total_votes": total_votes,
                    "percent": percent,
                },
            )
            if vote_created:
                created += 1
            else:
                updated += 1

            if processed % 1000 == 0:
                self.stdout.write(f"Processed {processed} rows...")

        f.close()

        self.stdout.write(self.style.SUCCESS("Import finished."))
        self.stdout.write(f"Rows processed: {processed}")
        self.stdout.write(f"Created: {created}, Updated: {updated}")
