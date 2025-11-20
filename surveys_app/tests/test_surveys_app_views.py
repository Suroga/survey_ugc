import pytest
from rest_framework.test import APIClient
from surveys_app.models import (
    Survey, Question, AnswerOption,
    UserSurveySession, UserAnswer
)
from django.contrib.auth.models import User


@pytest.mark.django_db
def test_start_survey_view_creates_session_and_returns_first_question():
    client = APIClient()

    user = User.objects.create_user(username="test", password="pass")
    client.force_authenticate(user)

    survey = Survey.objects.create(title="Test", author=user)
    q1 = Question.objects.create(survey=survey, text="Q1", order=1)
    AnswerOption.objects.create(question=q1, text="A1", order=1)

    url = f"/api/survey/{survey.id}/start/"
    response = client.post(url)

    assert response.status_code == 201
    assert "session_id" in response.data
    assert "question" in response.data

    session = UserSurveySession.objects.get(id=response.data["session_id"])
    assert session.user == user
    assert session.survey == survey


@pytest.mark.django_db
def test_next_question_view_returns_next_question_and_closes_session():
    client = APIClient()

    user = User.objects.create_user(username="test", password="pass")
    client.force_authenticate(user)

    survey = Survey.objects.create(title="Test", author=user)
    q1 = Question.objects.create(survey=survey, text="Q1", order=1)
    AnswerOption.objects.create(question=q1, text="A1", order=1)

    session = UserSurveySession.objects.create(user=user, survey=survey)

    # Пользователь уже ответил на q1 → session closes
    UserAnswer.objects.create(
        session=session,
        question=q1,
        option=AnswerOption.objects.first()
    )

    url = f"/api/survey/{survey.id}/next-question/"
    response = client.get(url)

    assert response.status_code == 200
    assert response.data["detail"] == "survey_completed"

    session.refresh_from_db()
    assert session.finished_at is not None


@pytest.mark.django_db
def test_submit_answers_saves_answers_and_finishes_survey():
    client = APIClient()

    user = User.objects.create_user(username="test", password="pass")
    client.force_authenticate(user)

    survey = Survey.objects.create(title="Test", author=user)
    q1 = Question.objects.create(survey=survey, text="Q1", order=1)
    q2 = Question.objects.create(survey=survey, text="Q2", order=2)

    a1 = AnswerOption.objects.create(question=q1, text="A1", order=1)
    a2 = AnswerOption.objects.create(question=q2, text="A2", order=1)

    session = UserSurveySession.objects.create(user=user, survey=survey)

    url = f"/api/survey/{survey.id}/submit-answers/"
    response = client.post(url, {
        "answers": [
            {"question_id": q1.id, "option_id": a1.id},
            {"question_id": q2.id, "option_id": a2.id},
        ]
    }, format="json")

    assert response.status_code == 201
    assert response.data["detail"] == "Answers saved"
    assert response.data["unanswered_questions"] == 0

    # Проверяем, что два ответа сохранилось
    assert UserAnswer.objects.filter(session=session).count() == 2

    # Сессия должна быть закрыта
    session.refresh_from_db()
    assert session.finished_at is not None
