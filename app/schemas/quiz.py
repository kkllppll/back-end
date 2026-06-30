from pydantic import BaseModel, ConfigDict, field_validator
import uuid

class AnswerOptionCreate(BaseModel):
    text: str
    is_correct: bool


class AnswerOptionRead(BaseModel):
    id: int
    text: str
    is_correct: bool

    model_config = ConfigDict(from_attributes=True)








class QuestionCreate(BaseModel):
    title: str
    allow_multiple_answers: bool = False
    answer_options: list[AnswerOptionCreate]

    @field_validator("answer_options")
    @classmethod
    def validate_answer_options(cls, v: list[AnswerOptionCreate]) -> list[AnswerOptionCreate]:
        if len(v) < 2:
            raise ValueError("Each question must have at least 2 answer options")
        if len(v) > 4:
            raise ValueError("Each question can have at most 4 answer options")
        return v


class QuestionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    allow_multiple_answers: bool
    answer_options: list[AnswerOptionRead]







class QuizCreate(BaseModel):
    title: str
    description: str | None = None
    questions: list[QuestionCreate]

    @field_validator("questions")
    @classmethod
    def validate_questions(cls, v: list[QuestionCreate]) -> list[QuestionCreate]:
        if len(v) < 2:
            raise ValueError("A quiz must have at least 2 questions")
        return v


class QuizUpdate(BaseModel):
    title: str | None = None
    description: str | None = None

    questions: list[QuestionCreate] | None = None


class QuizRead(BaseModel):
    id: int
    title: str
    description: str | None
    frequency: int
    company_id: uuid.UUID
    questions: list[QuestionRead]

    model_config = ConfigDict(from_attributes=True)


class QuizListResponse(BaseModel):
    items: list[QuizRead]
    total: int
    skip: int
    limit: int