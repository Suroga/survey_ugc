from django.db import models
from django.contrib.auth.models import User

class Survey(models.Model):
    title = models.CharField(max_length=255)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='surveys')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title[:15]

    class Meta:
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['author']),
        ]

class Question(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    order = models.PositiveSmallIntegerField(db_index=True)

    def __str__(self):
        return f"{self.order}:{self.survey.title[:15]}-> {self.text[:15]}"

    class Meta:
        unique_together = ('survey', 'order')
        ordering = ['order']

class AnswerOption(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    text = models.CharField(max_length=255)
    order = models.PositiveSmallIntegerField()

    def __str__(self):
        return f"{self.order}:{self.question.text[:15]} -> {self.text[:15]}"

    class Meta:
        unique_together = ('question', 'order')
        ordering = ['order']

class UserSurveySession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='survey_sessions')
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='sessions')
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        ended = True if self.finished_at else False
        return f"{self.user.username} - {ended}: {self.survey.title[:15]}"

    class Meta:
        unique_together = ('user', 'survey')

class UserAnswer(models.Model):
    session = models.ForeignKey(UserSurveySession, on_delete=models.PROTECT, related_name='answers', db_index=True)
    question = models.ForeignKey(Question, on_delete=models.PROTECT, related_name='user_answers')
    option = models.ForeignKey(AnswerOption, on_delete=models.PROTECT, related_name='selected_by')
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('session', 'question')
        indexes = [
            models.Index(fields=['question']),
            models.Index(fields=['option']),
        ]
