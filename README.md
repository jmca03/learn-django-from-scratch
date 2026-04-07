from django.core.management.commands import makemigrations# Learning Django from scratch
---
### Writing your first Django app
#### Differences
    This is a compilation of application to learn Django.
    Instead of creating multiple separate project,
    we are just creating application.
---
## App Registration Standard

_We are using the `polls` app to explain._

    Using 'polls' is a shortcut. 
    It just points Django to the folder and says "there's an app here." 
    It works fine for basic stuff, but it relies on Django using default settings to configure it.

    Using 'polls.apps.PollsConfig' is the explicit way. 
    It points Django directly to the app's specific configuration file (apps.py). 
    This guarantees that if you ever add custom settings to that app—like changing how its name looks in the Django admin panel or adding code that needs to run the moment your server starts—Django will actually load them.

    In short: 'polls' is the quick way that might ignore your custom configurations later. 'polls.apps.PollsConfig' is the safe, professional way that ensures all your app's features are properly loaded.

Example 1: Changing the App Name in the Admin Panel

By default, the Django Admin panel will just use your folder name ("Polls") in the sidebar. If you want it to look more professional or be more descriptive, you use verbose_name.

```python
# polls/apps.py
from django.apps import AppConfig

class PollsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'polls'
    
    # This changes how the app appears in the Django Admin interface
    verbose_name = 'User Voting System'
```

Example 2: Loading Signals when Django Starts

Signals allow decoupled applications get notified when actions occur elsewhere in the framework (like automatically creating a user profile whenever a new User is saved). To make signals work, Django needs to load them when the app starts using the ready() method.

```python
# polls/apps.py
import polls.apps
from django.apps import AppConfig


class PollsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'polls'

    def ready(self):
        # This code runs as soon as Django starts up.
        # We import our signals here so Django knows they exist.
        import polls.signals
```
---
# Database

### Create Migration

```python
python manage.py makemigrations
```

To check the raw query you can run the command:

```python
# Template: python manage.py sqlmigrate <app> <migration_number>
python manage.py sqlmigrate polls 0001
```

This will print the raw SQL on the console.

### Migrate the migration

```python
python manage.py migrate
```
---

## Reverse One-to-Many Relationship
    By default, to make the related model access its parent model,
    you need to,

```python

class Question(models.Model):
    text = models.CharField(max_length=200)
    published_at = models.DateTimeField('date published')

    ...

'''
The choices of the polls.
'''
class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    text = models.CharField(max_length=200)

    ...
```

    In order to access the `polls` choices, you need to call

```python
q = Question.objects.get(pk=1)
c = q.choice_set.all()
```

    While this works, the `choice_set` is not really human-readable.
    To make it more readable,

```python

class Question(models.Model):
    text = models.CharField(max_length=200)
    published_at = models.DateTimeField('date published')

    ...

'''
The choices of the polls.
'''
class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=200)

    ...

```
    This will allow you to access the choices using `q.choices.all()`.
---
# Namespace

```python
# polls/urls.py

from django.urls import path

from polls import views

# Set the namespace of the polls app
app_name = 'polls'
urlpatterns = [...]
```

    This will allow you to access the polls app using `polls:index`.
---

# Views

## Function-based Views
```python
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404

# polls/views.py
def index(request: HttpRequest) -> HttpResponse:
    """
    The index page of the polls app.

    Args:
        request (HttpRequest): The HTTP request object.

    Returns:
        HttpResponse: The HTTP response object.
    """
    import polls.models
    latest_question_list = polls.models.Question.objects.order_by("-published_at")[:5]

    return render(
        request,
        'polls/v1/index.html',
        {'latest_question_list': latest_question_list}
    )

# url.py
from django.urls import path
from polls import views

path('v1/', views.index, name='v1_index'),
```

## Class-based Views

### Using default template

#### ListView
```python
# polls/views.py
from django.views.generic import ListView
from django.db.models import QuerySet
from polls.models import Question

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
            (QuerySet): The latest 5 questions.
        """
        return Question.objects.order_by('-published_at')[:5]

# polls/urls.py
from django.urls import path
from polls.views import QuestionListView

path('', QuestionListView.as_view(), name='index'),
```

```html
<!-- polls/templates/polls/question_list.html -->
{% if latest_question_list %}
<ul>
    {% for question in latest_question_list %}
    <li><a href="{% url 'polls:detail' question.id %}">{{ question.text }}</a></li>
    {% endfor %}
</ul>
{% else %}
<p>No polls are available.</p>
{% endif %}
```

    The default template name should be <model>_list.html in order to properly render the list.


#### DetailView
```python
# polls/views.py
from django.views import generic
from polls.models import Question

class QuestionDetailView(generic.DetailView):
    """
    The detail view of the polls app.
    """
    model = Question

# polls/urls.py
from django.urls import path
from polls.views import QuestionDetailView
path('<int:pk>/', QuestionDetailView.as_view(), name='detail'),
```

```html
<!-- polls/templates/polls/question_detail.html -->
<form action="{% url 'polls:vote' question.id %}" method="post">
    {% csrf_token %}
    <fieldset>
        <legend><h1>{{ question.question_text }}</h1></legend>
        {% if error_message %}<p><strong>{{ error_message }}</strong></p>{% endif %}
        {% for choice in question.choices.all %}
        <input type="radio" name="choice" id="choice{{ forloop.counter }}" value="{{ choice.id }}">
        <label for="choice{{ forloop.counter }}">{{ choice.text }}</label><br>
        {% endfor %}
    </fieldset>
    <input type="submit" value="Vote">
</form>
```


### Using custom template

#### ListView

```python
# polls/views.py
from django.views.generic import ListView
from django.db.models import QuerySet
from polls.models import Question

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
            (QuerySet): The latest 5 questions.
        """
        return Question.objects.order_by('-published_at')[:5]

# polls/urls.py
from django.urls import path
from polls.views import IndexView

path('v2/', IndexView.as_view(), name='v2_index'),
```

```html
<!-- polls/templates/v2/index.html -->
{% if latest_question_list %}
<ul>
    {% for question in latest_question_list %}
    <li><a href="{% url 'polls:v2_detail' question.id %}">{{ question.text }}</a></li>
    {% endfor %}
</ul>
{% else %}
<p>No polls are available.</p>
{% endif %}

#### Customizing the queryset for the detail view
```python
# polls/views.py
from django.views import generic
from polls.models import Question

class QuestionDetailView(generic.DetailView):
    """
    The detail view of the polls app.
    """
    model = Question

    def get_queryset(self) -> QuerySet:
        """
        Override the default queryset to exclude future questions.

        Returns:
            (QuerySet): The questions that are published.
        """
        return Question.objects.filter(published_at__lte=timezone.now())

# polls/urls.py
from django.urls import path
from polls.views import QuestionDetailView
path('<int:pk>/', QuestionDetailView.as_view(), name='detail'),
```

```html
<!-- polls/templates/polls/question_detail.html -->
<form action="{% url 'polls:vote' question.id %}" method="post">
    {% csrf_token %}
    <fieldset>
        <legend><h1>{{ question.question_text }}</h1></legend>
        {% if error_message %}<p><strong>{{ error_message }}</strong></p>{% endif %}
        {% for choice in question.choices.all %}
        <input type="radio" name="choice" id="choice{{ forloop.counter }}" value="{{ choice.id }}">
        <label for="choice{{ forloop.counter }}">{{ choice.text }}</label><br>
        {% endfor %}
    </fieldset>
    <input type="submit" value="Vote">
</form>
```

#### DetailView

```python
# polls/views.py
from django.views import generic
from polls.models import Question

class DetailView(generic.DetailView):
    """
    The detail view of the polls app.
    """
    model = Question
    template_name = 'polls/v2/detail.html'

# polls/urls.py
from django.urls import path
from polls.views import DetailView
path('v2/<int:pk>/', DetailView.as_view(), name='v2_detail'),
```

```html
<!-- polls/templates/v2/detail.html -->
<form action="{% url 'polls:vote' question.id %}" method="post">
    {% csrf_token %}
    <fieldset>
        <legend><h1>{{ question.text }}</h1></legend>
        {% if error_message %}<p><strong>{{ error_message }}</strong></p>{% endif %}
        {% for choice in question.choices.all %}
        <input type="radio" name="choice" id="choice{{ forloop.counter }}" value="{{ choice.id }}">
        <label for="choice{{ forloop.counter }}">{{ choice.text }}</label><br>
        {% endfor %}
    </fieldset>
    <input type="submit" value="Vote">
</form>
```
---

# Shell

```python
python manage.py shell
```

---
# Templates

## Inside the App folder
1. Create a folder named `templates` inside the app folder.
2. Add namespace folder inside the `templates` folder.
   This is the recommended way to organize templates.
3. Create a file inside the namespace folder.

Example:

```html
<!-- polls/templates/polls/index.html -->
<!-- 
Notice that inside the templates folder, we have another folder called polls
This is the recommended way to organize templates.
-->
<h1>Polls</h1>
```
---
# Static Files

## Inside the App folder
1. Create a folder named `static` inside the app folder.
2. Add namespace folder inside the `static` folder.
   This is the recommended way to organize static files.
3. Create a file inside the namespace folder.

Example:
```css
/* polls/static/polls/style.css */
/*
Notice that inside the static folder,
There is another folder called polls.
This is the recommended way to organize static files.
 */
 */
*/
 */
h1 {
    color: red;
}

```

## Override the default template

Example: Override the Admin default template to change the Django administration to another text.
Note: This is not recommended approach for changing the text but rather it is only a good example.
See [Overriding the Admin attributes](#overriding-the-admin-attributes)

```html
<!-- templates/admin/base_site.html -->
{% extends "admin/base.html" %}

{% extends "admin/base.html" %}

{#{% block title %}{% if subtitle %}{{ subtitle }} | {% endif %}{{ title }} | {{ site_title|default:_('Django site admin') }}{% endblock %}#}
{% block title %}Learning Django from the scratch user{% endblock %}

{% block branding %}
{#    <div id="site-name"><a href="{% url 'admin:index' %}">{{ site_header|default:_('Django administration') }}</a></div>#}
<div id="site-name"><a href="{% url 'admin:index' %}">Learning Django from the scratch</a></div>
{% if user.is_anonymous %}
{% include "admin/color_theme_toggle.html" %}
{% endif %}
{% endblock %}

{% block nav-global %}{% endblock %}
```

Use this link to see all the default templates of admin:
https://github.com/django/django/tree/main/django/contrib/admin/templates/admin


---
# Admin

## Registering Models

```python
# polls/admin.py
from django.contrib import admin
from polls.models import Question

admin.site.register(Question)
```

### Customizing the Admin Interface

```python
# polls/admin.py
from django.contrib import admin
from polls.models import Question

class QuestionAdmin(admin.ModelAdmin):
    """
    Admin interface configuration for managing Question model.

    This class is used to define the custom behavior and appearance of the admin
    interface for the Question model. It allows reordering and grouping of fields
    to improve usability within the Django admin panel.

    Attributes:
        fieldsets (list): A list of fieldset configurations defining the groupings
            and order of fields to display in the admin form.
    """

    # Re-order the fields
    # fields = [
    #     'published_at',
    #     'text'
    # ]

    fieldsets = [
        (None, {'fields': ['text']}),
        ('Date Information', {'fields': ['published_at']}),
    ]
```

### Allowing creating Question with Choices

```python
# polls/admin.py
from django.contrib import admin
from polls.models import Question, Choice

class ChoiceInline(admin.TabularInline):
    """
    Represents an inline configuration for the Choice model in the admin interface.

    Provides a stacked layout for managing related Choice instances within the admin
    panel. This configuration is used to manage multiple Choice instances associated
    with a parent object.

    Attributes:
        model (Type[Model]): The model class associated with this inline, which is 
            Choice in this case.
        extra (int): The default number of empty forms displayed for adding 
            additional instances.
    """
    model = Choice
    extra = 3

class QuestionAdmin(admin.ModelAdmin):
    """
    Admin interface configuration for managing Question model.

    This class is used to define the custom behavior and appearance of the admin
    interface for the Question model. It allows reordering and grouping of fields
    to improve usability within the Django admin panel.

    Attributes:
        fieldsets (list): A list of fieldset configurations defining the groupings
            and order of fields to display in the admin form.
    """

fieldsets = [
    (None, {'fields': ['text']}),
    ('Date Information', {'fields': ['published_at']}),
]
inlines = [
    ChoiceInline,
]

admin.site.register(Question, QuestionAdmin)

```

### StackedInline
    
    This stacked layout is useful for displaying related objects in a compact,
    vertical format.

```python
# polls/admin.py
from django.contrib import admin
from polls.models import Question, Choice

class ChoiceInline(admin.StackedInline):
    ...
```

### TabularInline
    
    This tabular layout is useful for displaying related objects in a compact,
    horizontal format.

```python
# polls/admin.py
from django.contrib import admin
from polls.models import Question, Choice

class ChoiceInline(admin.TabularInline):
    ...
```
### Modify the model method
```python
# polls/models.py
import datetime

from django.contrib import admin
from django.db import models
from django.utils import timezone


class Question(models.Model):
    ...

    @admin.display(
        boolean=True,
        ordering='published_at',
        description='Published recently?',
    )
    def was_published_recently(self) -> bool:
        ...

```

### Filters

#### Other
```python
# polls/admin.py
from django.contrib import admin
from polls.models import Question

class QuestionAdmin(admin.ModelAdmin):
    ...
    list_filter = ['published_at']
    ...
```

#### Search bar
```python
# polls/admin.py
from django.contrib import admin
from django.db.models import Q
from polls.models import Question

class QuestionAdmin(admin.ModelAdmin):
    ...
    search_fields = ['text']
```

## Overriding the Admin attributes
```python
# learning_django_from_scratch/urls.py

# Site header for the admin site.
admin.site.site_header = 'Learning Django from Scratch'
# Tab title for the admin site.
admin.site.site_title = 'Learning Django from Scratch Administration'
# Tab title for the admin index page.
admin.site.index_title = 'Dashboard'
# ------

path('admin/', ...)
...

```

---
## References
https://docs.djangoproject.com/
