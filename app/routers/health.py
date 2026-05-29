from fastapi import APIRouter, status

router = APIRouter()



@router.get("/")
def health_check():
    return {
        "status_code": status.HTTP_200_OK,
        "detail": "ok",
        "result": "working"
        }



