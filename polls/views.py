from django.db.models import F, QuerySet
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.views.generic import ListView
from django.views import generic

from polls.models import Question, Choice

# Create your views here.
def index(request: HttpRequest) -> HttpResponse:
    """
    The index page of the polls app.

    Args:
        request (HttpRequest): The HTTP request object.

    Returns:
        HttpResponse: The HTTP response object.
    """
    import polls.models
    latest_question_list = polls.models.Question.objects.filter(
        published_at__lte=timezone.now()
    ).order_by("-published_at")[:5]

    return render(
        request,
        'polls/v1/index.html',
        {'latest_question_list': latest_question_list}
    )

class IndexView(ListView):
    """
    Generic view for displaying a list of objects
    Similar to the index view in the polls app.
    """
    template_name = 'polls/v2/index.html'
    context_object_name = 'latest_question_list'

    def get_queryset(self) -> QuerySet:
        """
        Default query set for the index view.

        Returns:
            (QuerySet): The latest 5 questions that is less than or equal to the current time.
        """
        return Question.objects.filter(published_at__lte=timezone.now()).order_by('-published_at')[:5]

class QuestionListView(ListView):
    """
    Generic view for displaying a list of questions.
    Similar to the index view and IndexView in the polls app.
    """
    context_object_name = 'latest_question_list'

    def get_queryset(self) -> QuerySet:
        """
        Default query set for the index view.

        Returns:
            (QuerySet): The latest 5 questions that is less than or equal to the current time.
        """
        return Question.objects.filter(published_at__lte=timezone.now()).order_by('-published_at')[:5]


def detail(request: HttpRequest, question_id: int) -> HttpResponse:
    """
    The detail page of the polls app.

    Args:
        request (HttpRequest): The HTTP request object.
        question_id (int): The ID of the question.

    Returns:
        HttpResponse: The HTTP response object.
    """
    import polls.models

    q = get_object_or_404(polls.models.Question, pk=question_id)
    return render(
        request,
        'polls/v1/detail.html',
        {'question': q}
    )

class DetailView(generic.DetailView):
    """
    The detail view of the polls app.
    """
    model = Question
    template_name = 'polls/v2/detail.html'

class QuestionDetailView(generic.DetailView):
    """
    The detail view of the polls app.
    """
    model = Question

    def get_queryset(self) -> QuerySet:
        """
        The queryset for the detail view.

        Returns:
            (QuerySet): The queryset of questions that are published at or before the current time.
        """
        return Question.objects.filter(published_at__lte=timezone.now())

def results(request: HttpRequest, question_id: int) -> HttpResponse:
    """
    The result page of the polls' app.

    Args:
        request (HttpRequest): The HTTP request object.
        question_id (int): The ID of the question.

    Returns:
        HttpResponse: The HTTP response object.
    """
    question = get_object_or_404(Question, pk=question_id)

    return render(
        request,
        'polls/v1/results.html',
        {'question': question}
    )

class ResultsView(generic.DetailView):
    """
    The results view of the polls' app.
    """
    model = Question
    template_name = 'polls/v2/results.html'

class PollResultsView(generic.DetailView):
    """
    The results view of the polls' app.
    """
    model = Question
    template_name = 'polls/results.html'

def vote(request: HttpRequest, question_id: int) -> HttpResponse|HttpResponseRedirect:
    """
    The vote page of the polls app.

    Args:
        request (HttpRequest): The HTTP request object.
        question_id (int): The ID of the question.

    Returns:
        HttpResponse|HttpResponseRedirect: The HTTP response object or redirect.
        If the vote is successful, it redirects to the results page.
        Otherwise, it renders the detail page with an error message.

    Exceptions:
        KeyError: If the choice key is not found in the POST data.
        Choice.DoesNotExist: If the choice does not exist.
    """
    question = get_object_or_404(Question, pk=question_id)


    try:
        selected_choice = question.choices.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):

        # If the path starts with '/polls/v1/', use the v1 template
        # If the path starts with '/polls/v2/', use the v2 template
        # Otherwise, use the default template
        if request.path.startswith('/polls/v1/'):
            template_name = 'polls/v1/detail.html'
        elif request.path.startswith('/polls/v2/'):
            template_name = 'polls/v2/detail.html'
        else:
            template_name = 'polls/detail.html'

        return render(request, template_name, {
            'question': question,
            'error_message': "You didn't select a choice.",
        })
    else:
        selected_choice.votes = F('votes') + 1
        selected_choice.save()

        return HttpResponseRedirect(
            reverse(
                'polls:results',
                args=(question.id,)
            )
        )
