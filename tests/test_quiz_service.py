import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException
from uuid import uuid4
from app.models.company import Company
from app.models.company_member import CompanyMember
from app.models.quiz import Quiz
from app.models.user import User
from app.models.enums import CompanyRole
from app.services.quiz import QuizService
from app.schemas.quiz import QuizCreate, QuestionCreate, AnswerOptionCreate, QuizUpdate


#factories

def make_user():
    user = MagicMock(spec=User)
    user.id = uuid4()
    return user


def make_company(owner_id=None):
    company = MagicMock(spec=Company)
    company.id = uuid4()
    company.owner_id = owner_id or uuid4()
    return company


def make_uow():
    uow = MagicMock()
    uow.commit = AsyncMock()
    uow.rollback = AsyncMock()
    uow.refresh = AsyncMock()
    return uow


def make_service(company_repo=None, member_repo=None, quiz_repo=None) -> QuizService:
    return QuizService(
        company_repository=company_repo or MagicMock(),
        member_repository=member_repo or MagicMock(),
        quiz_repository=quiz_repo or MagicMock(),
        uow=make_uow(),
    )



def make_answer_option(text="Option A", is_correct=False) -> AnswerOptionCreate:
    return AnswerOptionCreate(text=text, is_correct=is_correct)



def make_question(title="Question 1", allow_multiple=False, options=None) -> QuestionCreate:
    if options is None:
        options = [
            make_answer_option("A", is_correct=True),
            make_answer_option("B", is_correct=False),
        ]
    return QuestionCreate(
        title=title,
        allow_multiple_answers=allow_multiple,
        answer_options=options,
    )


def make_quiz_create(questions=None) -> QuizCreate:
    if questions is None:
        questions = [make_question("Q1"), make_question("Q2")]
    return QuizCreate(title="Test Quiz", description="Desc", questions=questions)


def make_quiz_orm(quiz_id=1, company_id=None) -> MagicMock:
    quiz = MagicMock(spec=Quiz)
    quiz.id = quiz_id
    quiz.title = "Test Quiz"
    quiz.description = "Desc"
    quiz.frequency = 0
    quiz.company_id = company_id or uuid4()
    quiz.questions = []
    return quiz


#create quiz check

@pytest.mark.asyncio
async def test_create_quiz_success_as_owner():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    quiz_orm = make_quiz_orm(company_id=company.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    quiz_repo = MagicMock()
    quiz_repo.create = AsyncMock(return_value=quiz_orm)

    service = make_service(company_repo=company_repo, quiz_repo=quiz_repo)
    data = make_quiz_create()

    result = await service.create_quiz(company.id, data, owner)

    quiz_repo.create.assert_awaited_once_with(company.id, data)
    assert result == quiz_orm




@pytest.mark.asyncio
async def test_create_quiz_success_as_admin():
    owner = make_user()
    admin_user = make_user()
    company = make_company(owner_id=owner.id)
    member = MagicMock(spec=CompanyMember)
    member.role = CompanyRole.admin

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=member)
    quiz_repo = MagicMock()
    quiz_repo.create = AsyncMock(return_value=make_quiz_orm())

    service = make_service(company_repo=company_repo, member_repo=member_repo, quiz_repo=quiz_repo)
    await service.create_quiz(company.id, make_quiz_create(), admin_user)

    quiz_repo.create.assert_awaited_once()


@pytest.mark.asyncio
async def test_create_quiz_member_forbidden():
    owner = make_user()
    plain_member_user = make_user()
    company = make_company(owner_id=owner.id)
    member = MagicMock(spec=CompanyMember)
    member.role = CompanyRole.member

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=member)

    service = make_service(company_repo=company_repo, member_repo=member_repo)

    with pytest.raises(HTTPException) as exc:
        await service.create_quiz(company.id, make_quiz_create(), plain_member_user)
    assert exc.value.status_code == 403



@pytest.mark.asyncio
async def test_create_quiz_company_not_found():
    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=None)

    service = make_service(company_repo=company_repo)

    with pytest.raises(HTTPException) as exc:
        await service.create_quiz(uuid4(), make_quiz_create(), make_user())
    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_create_quiz_zero_correct_answers_raises_422():
    owner = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    quiz_repo = MagicMock()

    service = make_service(company_repo=company_repo, quiz_repo=quiz_repo)

    bad_question = make_question(
        options=[
            make_answer_option("A", is_correct=False),
            make_answer_option("B", is_correct=False),
        ]
    )
    data = make_quiz_create(questions=[bad_question, make_question()])

    with pytest.raises(HTTPException) as exc:
        await service.create_quiz(company.id, data, owner)
    assert exc.value.status_code == 422
    quiz_repo.create.assert_not_called()



@pytest.mark.asyncio
async def test_create_quiz_two_correct_without_multiple_raises_422():
    owner = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)

    service = make_service(company_repo=company_repo)

    bad_question = make_question(
        allow_multiple=False,
        options=[
            make_answer_option("A", is_correct=True),
            make_answer_option("B", is_correct=True),
        ],
    )
    data = make_quiz_create(questions=[bad_question, make_question()])

    with pytest.raises(HTTPException) as exc:
        await service.create_quiz(company.id, data, owner)
    assert exc.value.status_code == 422



@pytest.mark.asyncio
async def test_create_quiz_multiple_answers_valid():
    owner = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    quiz_repo = MagicMock()
    quiz_repo.create = AsyncMock(return_value=make_quiz_orm())

    service = make_service(company_repo=company_repo, quiz_repo=quiz_repo)

    multi_question = make_question(
        allow_multiple=True,
        options=[
            make_answer_option("A", is_correct=True),
            make_answer_option("B", is_correct=True),
        ],
    )
    data = make_quiz_create(questions=[multi_question, make_question()])

    await service.create_quiz(company.id, data, owner)
    quiz_repo.create.assert_awaited_once()






#check get quizzes

@pytest.mark.asyncio
async def test_get_quizzes_success_as_member():
    owner = make_user()
    viewer = make_user()
    company = make_company(owner_id=owner.id)
    member = MagicMock(spec=CompanyMember)
    member.role = CompanyRole.member

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=member)
    quiz_repo = MagicMock()
    quizzes = [make_quiz_orm(1, company.id), make_quiz_orm(2, company.id)]
    quiz_repo.get_by_company = AsyncMock(return_value=(quizzes, 2))

    service = make_service(company_repo=company_repo, member_repo=member_repo, quiz_repo=quiz_repo)
    result = await service.get_quizzes(company.id, viewer, skip=0, limit=10)

    assert result.total == 2
    assert len(result.items) == 2
    assert result.skip == 0
    assert result.limit == 10


@pytest.mark.asyncio
async def test_get_quizzes_owner_does_not_need_member_row():
    owner = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=None)
    quiz_repo = MagicMock()
    quiz_repo.get_by_company = AsyncMock(return_value=([], 0))

    service = make_service(company_repo=company_repo, member_repo=member_repo, quiz_repo=quiz_repo)
    result = await service.get_quizzes(company.id, owner, skip=0, limit=10)

    assert result.total == 0
    member_repo.get_member.assert_not_called()


@pytest.mark.asyncio
async def test_get_quizzes_non_member_forbidden():
    owner = make_user()
    outsider = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=None)

    service = make_service(company_repo=company_repo, member_repo=member_repo)

    with pytest.raises(HTTPException) as exc:
        await service.get_quizzes(company.id, outsider, skip=0, limit=10)
    assert exc.value.status_code == 403


#check update quiz 

@pytest.mark.asyncio
async def test_update_quiz_success():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    existing_quiz = make_quiz_orm()
    updated_quiz = make_quiz_orm()
    updated_quiz.title = "Updated Title"

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    quiz_repo = MagicMock()
    quiz_repo.get_by_id = AsyncMock(return_value=existing_quiz)
    quiz_repo.update = AsyncMock(return_value=updated_quiz)

    service = make_service(company_repo=company_repo, quiz_repo=quiz_repo)
    data = QuizUpdate(title="Updated Title")

    result = await service.update_quiz(company.id, 1, data, owner)

    quiz_repo.update.assert_awaited_once_with(existing_quiz, data)
    assert result.title == "Updated Title"




@pytest.mark.asyncio
async def test_update_quiz_not_found():
    owner = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    quiz_repo = MagicMock()
    quiz_repo.get_by_id = AsyncMock(return_value=None)

    service = make_service(company_repo=company_repo, quiz_repo=quiz_repo)

    with pytest.raises(HTTPException) as exc:
        await service.update_quiz(company.id, 999, QuizUpdate(), owner)
    assert exc.value.status_code == 404




@pytest.mark.asyncio
async def test_update_quiz_member_forbidden():
    owner = make_user()
    plain_member_user = make_user()
    company = make_company(owner_id=owner.id)
    member = MagicMock(spec=CompanyMember)
    member.role = CompanyRole.member

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=member)
    quiz_repo = MagicMock()

    service = make_service(company_repo=company_repo, member_repo=member_repo, quiz_repo=quiz_repo)

    with pytest.raises(HTTPException) as exc:
        await service.update_quiz(company.id, 1, QuizUpdate(), plain_member_user)
    assert exc.value.status_code == 403
    quiz_repo.get_by_id.assert_not_called()


#check delete quiz

@pytest.mark.asyncio
async def test_delete_quiz_success():
    owner = make_user()
    company = make_company(owner_id=owner.id)
    quiz = make_quiz_orm()

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    quiz_repo = MagicMock()
    quiz_repo.get_by_id = AsyncMock(return_value=quiz)
    quiz_repo.delete = AsyncMock()

    service = make_service(company_repo=company_repo, quiz_repo=quiz_repo)
    await service.delete_quiz(company.id, 1, owner)

    quiz_repo.delete.assert_awaited_once_with(quiz)




@pytest.mark.asyncio
async def test_delete_quiz_not_found():
    owner = make_user()
    company = make_company(owner_id=owner.id)

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    quiz_repo = MagicMock()
    quiz_repo.get_by_id = AsyncMock(return_value=None)

    service = make_service(company_repo=company_repo, quiz_repo=quiz_repo)

    with pytest.raises(HTTPException) as exc:
        await service.delete_quiz(company.id, 999, owner)
    assert exc.value.status_code == 404
    quiz_repo.delete.assert_not_called()




@pytest.mark.asyncio
async def test_delete_quiz_member_forbidden():
    owner = make_user()
    plain_member_user = make_user()
    company = make_company(owner_id=owner.id)
    member = MagicMock(spec=CompanyMember)
    member.role = CompanyRole.member

    company_repo = MagicMock()
    company_repo.get_company_by_id = AsyncMock(return_value=company)
    member_repo = MagicMock()
    member_repo.get_member = AsyncMock(return_value=member)
    quiz_repo = MagicMock()

    service = make_service(company_repo=company_repo, member_repo=member_repo, quiz_repo=quiz_repo)

    with pytest.raises(HTTPException) as exc:
        await service.delete_quiz(company.id, 1, plain_member_user)
    assert exc.value.status_code == 403
    quiz_repo.get_by_id.assert_not_called()