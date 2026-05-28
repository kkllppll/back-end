# back-end


FastAPI backend application

## Setup

1. Create and activate virtual environment (Windows):
   python -m venv .venv
   .venv\Scripts\Activate.ps1

2. Install dependencies:
   pip install -r requirements.txt

3. Create .env file:
   copy .env.sample .env

## Run
```
uvicorn main:app --reload
```
## Tests

pytest -v