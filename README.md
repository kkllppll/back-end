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

3. Create .env file:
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