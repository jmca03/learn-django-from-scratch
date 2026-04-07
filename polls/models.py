import datetime

from django.contrib import admin
from django.db import models
from django.utils import timezone

# Create your models here.

class Question(models.Model):
    """
    Represents a question in the application.

    This class is used for managing questions with their text content and
    published date. The model supports functionalities such as retrieving a
    string representation of a question and determining whether a question
    was published recently.

    Attributes:
        text (models.CharField): The text content of the question, limited 
            to 200 characters.
        published_at (models.DateTimeField): The date and time when the 
            question was published.
    """
    text = models.CharField(max_length=200)
    published_at = models.DateTimeField('date published')

    def __str__(self) -> str:
        """
        Returns a string representation of the object.

        The `__str__` method is used to provide a human-readable textual representation
        of the instance. It typically returns a string that concisely describes the 
        object's main value or state.

        Returns:
            str: A string representation of the object.
        """
        return self.text

    class Meta:
        """
        Meta-information configuration for a Django model.

        Provides additional settings such as default ordering of querysets,
        and verbose names for the model in both singular and plural forms.

        Attributes:
            ordering (list): Specifies the default ordering of querysets for this model.
            verbose_name (str): Human-readable name for the model in singular form.
            verbose_name_plural (str): Human-readable name for the model in plural form.
        """
        # Default order of the model.
        ordering = ['-published_at']

        verbose_name = 'Question'
        verbose_name_plural = 'Questions'

    @admin.display(
        boolean=True,
        ordering='published_at',
        description='Published recently?',
    )
    def was_published_recently(self) -> bool:
        """
        Determines if the publication was recent.

        This method checks whether the `published_at` timestamp falls within the
        last day relative to the current time.

        Args:
            None

        Returns:
            bool: True if the `published_at` timestamp is within the last day;
            False otherwise.
        """
        days_ago = 1
        return self.published_at >= timezone.now() - datetime.timedelta(days=days_ago)


class Choice(models.Model):
    """
    Represents a choice related to a specific question in a survey or poll.

    This model is used to define the possible options for a given question. Each
    choice is associated with a specific question and tracks the number of votes
    it has received. It also provides a readable display for each choice.

    Attributes:
        question (ForeignKey): The related question that this choice belongs to.
        text (CharField): The text of the choice, representing the selectable option.
        votes (IntegerField): The number of votes the choice has received.
    """
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=200)
    votes = models.IntegerField(default=0)

    def __str__(self) -> str:
        """
        Returns the string representation of the object.

        This method provides a way to represent the object as a string, typically for
        readability or debugging purposes.

        Returns:
            str: The string representation of the object.
        """
        return self.text

    class Meta:
        """
        Defines metadata for the model.

        The purpose of this meta class is to provide metadata options for the
        associated Django model. This includes specifying a human-readable singular
        and plural name for the model that will be used in the Django admin
        interface and other contexts.

        Attributes:
            verbose_name (str): The singular, human-readable name for the model.
            verbose_name_plural (str): The plural, human-readable name for the model.
        """
        verbose_name = 'Choice'
        verbose_name_plural = 'Choices'



