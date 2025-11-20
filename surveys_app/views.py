from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone
from .models import Survey, UserSurveySession, Question, UserAnswer, AnswerOption
from .serializers import QuestionSerializer, UserAnswerInputSerializer

class StartSurveyView(APIView):
    """
    Создаёт новую сессию пользователя для опроса
    и возвращает первый вопрос.
    """
    def post(self, request, survey_id):
        user = request.user
        survey = get_object_or_404(Survey, pk=survey_id)

        existing_session = UserSurveySession.objects.filter(user=user, survey=survey).first()
        if existing_session:
            return Response(
                {"detail": "Survey already started"},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            session = UserSurveySession.objects.create(user=user, survey=survey)

        next_question = Question.objects.filter(survey=survey).order_by('order').first()
        if not next_question:
            return Response({"detail": "Survey has no questions"}, status=status.HTTP_404_NOT_FOUND)

        serializer = QuestionSerializer(next_question)
        return Response({
            "session_id": session.id,
            "question": serializer.data
        }, status=status.HTTP_201_CREATED)

class NextQuestionView(APIView):
    """
    Возвращает следующией вопрос опроса,
    если такового нет, завершаем сессию
    """
    def get(self, request, survey_id):
        user = request.user
        
        session = get_object_or_404(UserSurveySession, user=user, survey_id=survey_id)

        answered_q_ids = set(session.answers.values_list("question_id", flat=True))

        next_question = (
            Question.objects
            .filter(survey_id=survey_id)
            .exclude(id__in=answered_q_ids)
            .order_by("order")
            .first()
        )

        if not next_question:
            return Response({"detail": "survey_completed"}, status=200)

        serializer = QuestionSerializer(next_question)
        return Response(serializer.data)


class UserAnswersSubmitView(APIView):
    """
    Сохраняет массив ответов пользователя на вопросы.
    """
    def post(self, request, survey_id):
        user = request.user
        session = get_object_or_404(UserSurveySession, user=user, survey_id=survey_id)

        if session.finished_at is not None:
            return Response({"detail": "Survey already completed"}, status=status.HTTP_400_BAD_REQUEST)

        answers_data = request.data.get("answers")
        if not isinstance(answers_data, list) or not answers_data:
            return Response({"detail": "Invalid answers"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = UserAnswerInputSerializer(data=answers_data, many=True)
        serializer.is_valid(raise_exception=True)
        validated_answers = serializer.validated_data

        user_answers_to_create = []

        for item in validated_answers:
            question_id = item['question_id']
            option_id = item['option_id']

            if not Question.objects.filter(pk=question_id, survey_id=survey_id).exists():
                return Response({"detail": f"Question {question_id} does not belong to survey"}, status=400)

            if not AnswerOption.objects.filter(pk=option_id, question_id=question_id).exists():
                return Response({"detail": f"Option {option_id} does not belong to question {question_id}"}, status=400)

            user_answers_to_create.append(UserAnswer(
                session=session,
                question_id=question_id,
                option_id=option_id
            ))

        with transaction.atomic():
            for ua in user_answers_to_create:
                try:
                    ua.save()
                except Exception as e:
                    continue

        unanswered_count = Question.objects.filter(survey_id=survey_id).exclude(
            id__in=session.answers.values_list("question_id", flat=True)
        ).count()
        if unanswered_count == 0 and session.finished_at is None:
            session.finished_at = timezone.now()
            session.save(update_fields=['finished_at'])

        return Response({"detail": "Answers saved", "unanswered_questions": unanswered_count}, status=201)