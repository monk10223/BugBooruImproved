# BugBooru Improved

A tag-based image board built with Django and Django REST Framework. Users upload images, tag them, search by tags, comment, favourite and report posts. Moderators resolve reports from a dedicated page. Thumbnails are generated and old reports are cleaned up in the background with Celery.

**Live demo:** http://16.170.111.11/


## Demo accounts

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `wadiyatalkinabeet` |
| Regular user | `regularuser` | `badabingbadabong123` |

## Features

- **Public section:** home page with tag search, post gallery with pagination, post details with comments, recent comments, most used tags.
- **Private section:** register, log in, log out, upload posts, edit tags, comment, favourite posts, report viewer, manage your profile (bio and avatar).
- **Search:** enter tags separated by commas; a post must contain every tag you list.
- **Moderation:** admins see a list of reports and resolve them.
- **Background jobs:** thumbnails for new posts and a daily cleanup of resolved reports.
- **REST API:** read posts publicly, create and manage posts with authentication.

## Tech stack

Django 6.1, Django REST Framework, PostgreSQL, Celery with Redis, Gunicorn, Nginx, Docker Compose, Pillow.

## Project structure

| App | Responsibility |
|---|---|
| `accounts` | Profile model (extends the built-in User), registration, login, profile pages, avatar validation |
| `posts` | Posts, reports, favourites, search, the thumbnail and cleanup Celery tasks, custom template filter |
| `comments` | Comments on posts, with validation (length, no links) |
| `tags` | Tag model, tag parsing and validation, most used tags page |
| `api` | REST API serializers, views and permissions |
| `bugbooruimproved` | Project settings, Celery app, shared permission mixins, home page |

### Data model

| Model | Notes |
|---|---|
| `User` / `Profile` | One-to-one. The profile holds the bio, avatar and favourites. A signal creates it when a user is created |
| `Post` | Image, thumbnail, author, tags, created date |
| `Comment` | Text, post, author |
| `Report` | Post, reporter, reason, details, resolved flag |
| `Tag` | Unique name (lowercase letters and underscores only) |

Many-to-one: `Post.author`, `Comment.post`, `Comment.author`, `Report.post`, `Report.reporter`.
Many-to-many: `Post.tags`, `Profile.favorites`.

## User groups and permissions

Two groups are defined in the admin site and shipped as a fixture (`accounts/fixtures/groups.json`):

| Group | Permissions |
|---|---|
| `Admins` | Every permission on posts, comments, reports, tags and profiles, plus user and group management |
| `RegularUsers` | Add, change, delete and view on posts, comments, reports, tags and profiles |

On the site itself, access works like this:

| Action | Who |
|---|---|
| Browse posts, tags, recent comments | Everyone |
| Upload, favourite and report posts, view profiles | Logged-in users |
| Edit a post's tags | Any logged-in user (intentional, wiki-style, as on other image boards) |
| Delete a post or comment | Its author, or an admin |
| Edit a comment or a profile | Its owner only |
| View and resolve reports | Admins only |

"Admin" means a member of the `Admins` group, or a staff member, or a superuser.

## Getting started with Docker

Requires Docker and Docker Compose.

```bash
git clone https://github.com/YOUR-USERNAME/bugbooruimproved.git
cd bugbooruimproved
cp .env.example .env
```

Edit `.env`: set `SECRET_KEY` and `POSTGRES_PASSWORD`. Generate a key with:

```bash
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
```

Start everything:

```bash
docker compose up -d --build
docker compose exec web python manage.py loaddata groups
docker compose exec web python manage.py createsuperuser
```

Open http://localhost. The `web` container applies migrations and collects static files on every start.

If port 80 is taken, change the nginx port mapping in `docker-compose.yaml` (for example `"8080:80"`) and set `CSRF_TRUSTED_ORIGINS=http://localhost:8080` in `.env`.

### Services

| Service | Purpose |
|---|---|
| `db` | PostgreSQL |
| `redis` | Celery broker |
| `web` | Django served by Gunicorn |
| `worker` | Celery worker (thumbnails and cleanup) |
| `beat` | Celery scheduler (daily cleanup) |
| `nginx` | Serves static and media files, proxies everything else to `web` |

Useful commands:

```bash
docker compose ps
docker compose logs -f web      # or worker, beat, nginx, db, redis
docker compose up -d --build    # after changing code
docker compose down             # stop, keep data
docker compose down -v          # stop and DELETE the database and media volumes
```

## Running locally without the web container

Run only the database and Redis in Docker, and Django on your machine:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
docker compose up -d db redis
python manage.py migrate
python manage.py loaddata groups
python manage.py createsuperuser
python manage.py runserver
```

In two more terminals, start the background workers:

```bash
celery -A bugbooruimproved worker --loglevel=info
celery -A bugbooruimproved beat --loglevel=info
```

## Environment variables

Copy `.env.example` to `.env`.

| Variable | Description | Example |
|---|---|---|
| `DEBUG` | `True` only for local development. Anything else is off | `False` |
| `SECRET_KEY` | Django secret key. Wrap in single quotes | `'...'` |
| `ALLOWED_HOSTS` | Comma-separated hostnames. Required | `localhost,127.0.0.1` |
| `CSRF_TRUSTED_ORIGINS` | Origins allowed to submit forms, including scheme | `http://localhost` |
| `POSTGRES_DB` | Database name (created on first start of the `db` container) | `bugbooru` |
| `POSTGRES_USER` | Database user | `bugbooru` |
| `POSTGRES_PASSWORD` | Database password | `change-me` |
| `POSTGRES_HOST` | `127.0.0.1` locally, `db` inside Docker (set automatically by Compose) | `127.0.0.1` |
| `POSTGRES_PORT` | Database port | `5432` |
| `REDIS_URL` | Celery broker (set automatically to `redis://redis:6379/0` inside Docker) | `redis://127.0.0.1:6379/0` |
| `REPORT_RETENTION_DAYS` | Resolved reports older than this are deleted | `30` |

The database values only apply the first time the `db` volume is created. To change them afterwards, run `docker compose down -v` (this deletes the data).

## Background tasks (Celery)

| Task | Trigger | What it does |
|---|---|---|
| `generate_thumbnail` | A `post_save` signal queues it when a post is created | Creates a 300x300 JPEG thumbnail and stores it on the post |
| `purge_resolved_reports` | Celery beat, daily at 03:00 | Deletes resolved reports older than `REPORT_RETENTION_DAYS` |

The thumbnail is queued with `transaction.on_commit`, so the worker never runs before the post exists. Pages show the
