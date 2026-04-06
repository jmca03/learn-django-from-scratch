import datetime

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from polls.models import Question


# Create your tests here.

class QuestionModelTests(TestCase):
    def test_was_published_recently_with_future_question(self) -> None:
        """
        was_published_recenty() returns False for questions whose published_at is in the future.

        Returns:
            (None): The test cases asserts that the function returns True
        """
        time = timezone.now() + datetime.timedelta(days=30)
        future_question = Question(published_at=time)
        self.assertIs(future_question.was_published_recently(), True)

    def test_was_published_recently_with_old_question(self) -> None:
        """
        was_published_recently() returns False for questions whose published_at is older than 1 day.

        Returns:
            (None): The test cases asserts that the function returns False
        """
        time = timezone.now() - datetime.timedelta(days=1, seconds=1)
        old_question = Question(published_at=time)
        self.assertIs(old_question.was_published_recently(), False)

    def test_was_published_recently_with_recent_question(self) -> None:
        """
        was_published_recently() returns True for questions whose published_at
        is within the last day.

        Returns:
            (None): The test cases asserts that the function returns True
        """
        time = timezone.now() - datetime.timedelta(hours=23, minutes=59, seconds=59)
        recent_question = Question(published_at=time)
        self.assertIs(recent_question.was_published_recently(), True)


def create_question(text: str, days: int) -> Question:
    """
    Utility function to create a question.

    Args:
        text (str): The text of the question.
        days (int): The number of days to offset the published_at date from now.

    Returns:
        (Question): The created question.
    """
    time = timezone.now() + datetime.timedelta(days=days)
    return Question.objects.create(text=text, published_at=time)

class QuestionIndexViewTests(TestCase):
    """
    Test cases for the QuestionIndexView.
    """
    def test_no_questions(self) -> None:
        """
        Test that no questions are displayed if none exist.

        Returns:
            (None): The test cases asserts that no questions are displayed if none exist.
        """
        response = self.client.get(reverse('polls:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No polls are available.")
        self.assertQuerySetEqual(response.context['latest_question_list'], [])

    def test_past_question(self) -> None:
        """
        Test that past questions are displayed if they are published within the last day.

        Returns:
            (None): The test cases asserts that past questions are displayed if they are published within the last day.
        """
        question = create_question(text="Past question.", days=-30)
        response = self.client.get(reverse('polls:index'))
        self.assertQuerySetEqual(
            response.context['latest_question_list'],
            [question],
        )

    def test_future_question(self) -> None:
        """
        Test that future questions are not displayed if they are published in the future.

        Returns:
            (None): The test cases asserts that future questions are not displayed if they are published in the future.
        """

        question = create_question(text="Future question.", days=30)
        response = self.client.get(reverse('polls:index'))
        self.assertContains(response, "No polls are available.")
        self.assertQuerySetEqual(response.context['latest_question_list'], [])

    def test_future_question_and_past_question(self) -> None:
        """
        Test that both past and future questions are displayed if they are published within the last day and in the future respectively.

        Returns:
            (None): The test cases asserts that both past and future questions are displayed if they are published within the last day and in the future respectively.
        """
        question = create_question(text="Past question.", days=-30)
        create_question(text="Future question.", days=30)
        response = self.client.get(reverse('polls:index'))
        self.assertQuerySetEqual(
            response.context['latest_question_list'],
            [question],
        )

    def test_two_past_questions(self) -> None:
        """
        Test that only the two most recent questions are displayed.

        Returns:
            (None): The test cases asserts that only the two most recent questions are displayed.
        """
        question1 = create_question(text="Past question 1.", days=-30)
        question2 = create_question(text="Past question 2.", days=-5)
        response = self.client.get(reverse('polls:index'))
        self.assertQuerySetEqual(
            response.context['latest_question_list'],
            [question2, question1],
        )


class QuestionDetailViewTests(TestCase):
    """
    Test cases for the Question detail view.
    """
    def test_future_question(self) -> None:
        """
        Test that the detail view of a question with a future published_at date returns a 404 not found.

        Returns:
            (None): The test cases assert that the detail view of a question with a future published_at date returns a 404 not found.
        """
        future_question = create_question(text="Future question.", days=30)
        url = reverse('polls:detail', kwargs={'pk': future_question.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_past_question(self) -> None:
        """
        Test that the detail view of a question with a past published_at date returns a 200 OK.

        Returns:
            (None): The test cases asserts that the detail view of a question with a past published_at date returns a 200 OK.
        """
        past_question = create_question(text="Past question.", days=-5)
        url = reverse('polls:detail', kwargs={'pk': past_question.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)