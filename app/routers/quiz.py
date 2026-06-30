import uuid
from fastapi import APIRouter, Depends, status
from app.dependencies import get_quiz_service
from app.models.user import User
from app.schemas.pagination import PaginationParams
from app.schemas.quiz import QuizCreate, QuizListResponse, QuizRead, QuizUpdate
from app.services.auth import get_current_user
from app.services.quiz import QuizService



router = APIRouter(tags=["quizzes"])




@router.post(
    "/companies/{company_id}/quizzes",
    response_model=QuizRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_quiz(
    company_id: uuid.UUID,
    data: QuizCreate,
    current_user: User = Depends(get_current_user),
    service: QuizService = Depends(get_quiz_service),
) -> QuizRead:
    return await service.create_quiz(company_id, data, current_user)




@router.get(
    "/companies/{company_id}/quizzes",
    response_model=QuizListResponse,
    status_code=status.HTTP_200_OK,
)
async def list_quizzes(
    company_id: uuid.UUID,
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_user),
    service: QuizService = Depends(get_quiz_service),
) -> QuizListResponse:
    return await service.get_quizzes(
        company_id, current_user, pagination.skip, pagination.limit
    )





@router.put(
    "/companies/{company_id}/quizzes/{quiz_id}",
    response_model=QuizRead,
    status_code=status.HTTP_200_OK,
)
async def update_quiz(
    company_id: uuid.UUID,
    quiz_id: int,
    data: QuizUpdate,
    current_user: User = Depends(get_current_user),
    service: QuizService = Depends(get_quiz_service),
) -> QuizRead:
    return await service.update_quiz(company_id, quiz_id, data, current_user)




@router.delete(
    "/companies/{company_id}/quizzes/{quiz_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_quiz(
    company_id: uuid.UUID,
    quiz_id: int,
    current_user: User = Depends(get_current_user),
    service: QuizService = Depends(get_quiz_service),
) -> None:
    await service.delete_quiz(company_id, quiz_id, current_user)