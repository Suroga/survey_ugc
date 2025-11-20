from django.contrib import admin
from .models import Survey, Question, AnswerOption, UserSurveySession, UserAnswer

admin.site.register(Survey)
admin.site.register(Question)
admin.site.register(AnswerOption)
admin.site.register(UserSurveySession)
admin.site.register(UserAnswer)
