# back-end


FastAPI backend application

## Setup

1. Create and activate virtual environment (Windows):
```
python -m venv .venv
```
```
.venv\Scripts\Activate.ps1
```

2. Install dependencies:
```
pip install -r requirements.txt
```

3. Create .env file and fill in your values (see .env.sample for reference):
```
copy .env.sample .env
```

## Run
```
uvicorn main:app --reload
```
## Tests
```
pytest
```



## Docker

1. Build the image:
```
docker build -t back-end .
```

2. Run the container:
```
docker run -p 8000:8000 back-end
```

App will be available at: 

http://localhost:8000


Health check endpoint:
http://localhost:8000/




## Database and Redis Setup

The app uses **PostgreSQL** and **Redis** managed via Docker Compose.

**Note:** Before running, make sure `.env` file exists and is filled in. See Setup step 3.


### Run with Docker Compose

1. Start all services (backend + postgres + redis):
```
docker compose up --build
```

2. Stop all services:
```
docker compose down
```

3. Stop and remove volumes (clears database data):
```
docker compose down -v
```


## Database Migrations

Project uses Alembic for database migrations.

### Run migrations

Migrations run inside Docker container.

**1. Start containers:**
```
docker compose up -d
```

**2. Enter backend container:**
```
docker compose exec backend bash
```

**3. Create new migration:**
```
alembic revision --autogenerate -m "migration name"
```

**4. Apply migrations:**
```
alembic upgrade head
```

**5. Check table in DB:**
```
docker compose exec postgres psql -U user -d dbname
\d users
```