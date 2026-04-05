from django.db.models import F
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.urls import reverse

from polls.models import Question, Choice

# Create your views here.

'''
The index page of the polls app.

Args:
    request (HttpRequest): The HTTP request object.

Returns:
    HttpResponse: The HTTP response object.
'''


def index(request: HttpRequest) -> HttpResponse:
    import polls.models
    latest_question_list = polls.models.Question.objects.order_by("-published_at")[:5]
    output = ", ".join([q.text for q in latest_question_list])

    return render(
        request,
        'polls/index.html',
        {'latest_question_list': latest_question_list}
    )


'''
The detail page of the polls app.

Args:
    request (HttpRequest): The HTTP request object.
    question_id (int): The ID of the question.
    
Returns:
    HttpResponse: The HTTP response object.
'''


def detail(request: HttpRequest, question_id: int) -> HttpResponse:
    import polls.models

    q = get_object_or_404(polls.models.Question, pk=question_id)
    return render(
        request,
        'polls/detail.html',
        {'question': q}
    )


'''
The results page of the polls app.

Args:
    request (HttpRequest): The HTTP request object.
    question_id (int): The ID of the question.
    
Returns:
    HttpResponse: The HTTP response object.
'''


def results(request: HttpRequest, question_id: int) -> HttpResponse:
   question = get_object_or_404(Question, pk=question_id)

   return render(
        request,
        'polls/results.html',
        {'question': question}
    )


'''
The vote page of the polls app.

Args:
    request (HttpRequest): The HTTP request object.
    question_id (int): The ID of the question.
    
Returns:
    HttpResponse: The HTTP response object.
'''


'''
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
'''
def vote(request: HttpRequest, question_id: int) -> HttpResponse|HttpResponseRedirect:
    question = get_object_or_404(Question, pk=question_id)

    try:
        selected_choice = question.choices.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):
        return render(request, 'polls/detail.html', {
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
