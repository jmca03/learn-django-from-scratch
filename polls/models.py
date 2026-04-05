import datetime

from django.db import models
from django.utils import timezone

# Create your models here.

'''
The questions for polls
'''
class Question(models.Model):
    text = models.CharField(max_length=200)
    published_at = models.DateTimeField('date published')

    '''
    The readable display for each question.
    
    Returns
        (str): The question's text
    
    '''
    def __str__(self) -> str:
        return self.text

    '''
    The metadata of the model.
    '''
    class Meta:
        # Default order of the model.
        ordering = ['-published_at']

        verbose_name = 'Question'
        verbose_name_plural = 'Questions'

    '''
    Determine if the question was published recently (Default is 1 day)
    
    Returns:
        (bool): True if the question was published recently
    '''
    def was_published_recently(self) -> bool:
        days_ago = 1
        return self.published_at >= timezone.now() - datetime.timedelta(days=days_ago)


'''
The choices of the polls.
'''
class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=200)
    votes = models.IntegerField(default=0)

    '''
    The readable display for each choice.
    
    Returns:
        (str): The choice's text
    '''
    def __str__(self) -> str:
        return self.text

    '''
    The metadata of the model.
    '''
    class Meta:
        verbose_name = 'Choice'
        verbose_name_plural = 'Choices'



