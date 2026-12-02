# Fieldnotes

A Django journal app where each signed-in user can create, read, update, and delete their own entries. Entries are linked to their owner with a foreign key. Users can sign up, log in, and log out.

## Run locally

```sh
python3 -m pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py setup_roles
python3 manage.py createsuperuser
python3 manage.py runserver
```

Open `http://127.0.0.1:8000/` and create an account. Use `/admin/` to add users to the `Journal Moderators` group. Members of that group, and superusers, can view and manage entries across owners; regular users are limited to their own entries.

Set `DJANGO_SECRET_KEY` and `DJANGO_DEBUG=false` when configuring the app for deployment. The fallback secret is for local development only.
