from django.urls import path
from .views import StartSurveyView, NextQuestionView, UserAnswersSubmitView

urlpatterns = [
    path('survey/<int:survey_id>/start/', StartSurveyView.as_view(), name='start-survey'),
    path('survey/<int:survey_id>/next-question/', NextQuestionView.as_view(), name='next-question'),
    path('survey/<int:survey_id>/submit-answers/', UserAnswersSubmitView.as_view(), name='submit-answers'),
]