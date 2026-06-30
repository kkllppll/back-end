from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
import uuid
from app.models.quiz import Quiz
from app.models.question import Question
from app.models.answer_option import AnswerOption
from app.schemas.quiz import QuizCreate, QuizUpdate



class QuizRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db



    async def _load_full(self, quiz_id: int) -> Quiz | None:
        """load a quiz together with its questions and answer options"""
        result = await self.db.execute(
            select(Quiz)
            .options(
                selectinload(Quiz.questions).selectinload(Question.answer_options)
            )
            .where(Quiz.id == quiz_id)
        )
        return result.scalar_one_or_none()
    



    def _build_questions(self, questions_data: list) -> list[Question]:
        questions = []
        for q_data in questions_data:
            question = Question(
                title=q_data.title,
                allow_multiple_answers=q_data.allow_multiple_answers,
            )
            question.answer_options = [
                AnswerOption(text=opt.text, is_correct=opt.is_correct)
                for opt in q_data.answer_options
            ]
            questions.append(question)
        return questions





    async def create(self, company_id: uuid.UUID, data: QuizCreate) -> Quiz:
            quiz = Quiz(
                title=data.title,
                description=data.description,
                company_id=company_id,
            )
            quiz.questions = self._build_questions(data.questions)

            self.db.add(quiz)
            await self.db.flush()

            return await self._load_full(quiz.id)
    


    async def get_by_id(self, quiz_id: int) -> Quiz | None:
        return await self._load_full(quiz_id)
    



    async def get_by_company(
        self,
        company_id: uuid.UUID,
        skip: int,
        limit: int,
    ) -> tuple[list[Quiz], int]:
        total_result = await self.db.execute(
            select(func.count()).select_from(Quiz).where(Quiz.company_id == company_id)
        )
        total = total_result.scalar_one()

        result = await self.db.execute(
            select(Quiz)
            .options(
                selectinload(Quiz.questions).selectinload(Question.answer_options)
            )
            .where(Quiz.company_id == company_id)
            .offset(skip)
            .limit(limit)
            .order_by(Quiz.id)
        )
        return list(result.scalars().all()), total
    



    async def update(self, quiz: Quiz, data: QuizUpdate) -> Quiz:
        if data.title is not None:
            quiz.title = data.title
        if data.description is not None:
            quiz.description = data.description

        if data.questions is not None:
            quiz.questions.clear()
            await self.db.flush()

            quiz.questions = self._build_questions(data.questions)
            await self.db.flush()

        return await self._load_full(quiz.id)
    


    async def delete(self, quiz: Quiz) -> None:
        await self.db.delete(quiz)