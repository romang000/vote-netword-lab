# Django Vote Results DB (PostgreSQL + Jinja2)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 manage.py makemigrations
python3 manage.py migrate
python manage.py import_county_csv --path governors_county.csv
python manage.py runserver
```