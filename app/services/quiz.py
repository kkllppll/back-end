import uuid
from fastapi import HTTPException, status
from app.core.unit_of_work import UnitOfWork
from app.models.enums import CompanyRole
from app.models.quiz import Quiz
from app.models.user import User
from app.repositories.company import CompanyRepository
from app.repositories.company_member import CompanyMemberRepository
from app.repositories.quiz import QuizRepository
from app.schemas.quiz import QuizCreate, QuizListResponse, QuizRead, QuizUpdate



class QuizService:
    def __init__(
        self,
        company_repository: CompanyRepository,
        member_repository: CompanyMemberRepository,
        quiz_repository: QuizRepository,
        uow: UnitOfWork,
    ) -> None:
        self.company_repository = company_repository
        self.member_repository = member_repository
        self.quiz_repository = quiz_repository
        self.uow = uow




    async def _get_company_or_404(self, company_id: uuid.UUID):
        company = await self.company_repository.get_company_by_id(company_id)
        if not company:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Company not found",
            )
        return company



    async def _require_member(self, company_id: uuid.UUID, current_user: User):
        company = await self._get_company_or_404(company_id)
        if company.owner_id == current_user.id:
            return
        member = await self.member_repository.get_member(company_id, current_user.id)
        if not member:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a member of this company",
            )



    async def _require_admin_or_owner(self, company_id: uuid.UUID, current_user: User):
        company = await self._get_company_or_404(company_id)

        if company.owner_id == current_user.id:
            return 

        member = await self.member_repository.get_member(company_id, current_user.id)
        if not member or member.role != CompanyRole.admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only company owners and admins can perform this action",
            )



    def _validate_correct_answers(self, questions: list) -> None:
        for idx, q in enumerate(questions, start=1):
            correct_count = sum(1 for opt in q.answer_options if opt.is_correct)

            if not q.allow_multiple_answers and correct_count != 1:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail=(
                        f"Question {idx}: single-answer questions must have "
                        f"exactly 1 correct option, got {correct_count}"
                    ),
                )
            if q.allow_multiple_answers and correct_count < 1:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail=(
                        f"Question {idx}: multiple-answer questions must have "
                        f"at least 1 correct option"
                    ),
                )




    async def _get_quiz_or_404(self, quiz_id: int) -> Quiz:
        quiz = await self.quiz_repository.get_by_id(quiz_id)
        if quiz is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Quiz not found",
            )
        return quiz






    async def create_quiz(
        self,
        company_id: uuid.UUID,
        data: QuizCreate,
        current_user: User,
    ) -> Quiz:
        await self._require_admin_or_owner(company_id, current_user)
        self._validate_correct_answers(data.questions)

        try:
            quiz = await self.quiz_repository.create(company_id, data)
            await self.uow.commit()
            return quiz
        except HTTPException:
            raise
        except Exception:
            await self.uow.rollback()
            raise




    async def get_quizzes(
        self,
        company_id: uuid.UUID,
        current_user: User,
        skip: int,
        limit: int,
    ) -> QuizListResponse:
        await self._require_member(company_id, current_user)

        quizzes, total = await self.quiz_repository.get_by_company(company_id, skip, limit)
        return QuizListResponse(
            items=[QuizRead.model_validate(q) for q in quizzes],
            total=total,
            skip=skip,
            limit=limit,
        )
    



    async def update_quiz(
        self,
        company_id: uuid.UUID,
        quiz_id: int,
        data: QuizUpdate,
        current_user: User,
    ) -> Quiz:
        await self._require_admin_or_owner(company_id, current_user)

        if data.questions is not None:
            self._validate_correct_answers(data.questions)

        quiz = await self._get_quiz_or_404(quiz_id)

        try:
            updated = await self.quiz_repository.update(quiz, data)
            await self.uow.commit()
            return updated
        except HTTPException:
            raise
        except Exception:
            await self.uow.rollback()
            raise




    async def delete_quiz(
        self,
        company_id: uuid.UUID,
        quiz_id: int,
        current_user: User,
    ) -> None:
        await self._require_admin_or_owner(company_id, current_user)
        quiz = await self._get_quiz_or_404(quiz_id)

        try:
            await self.quiz_repository.delete(quiz)
            await self.uow.commit()
        except HTTPException:
            raise
        except Exception:
            await self.uow.rollback()
            raise