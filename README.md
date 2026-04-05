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


# Shell

```python
python manage.py shell
```


---
## References
https://docs.djangoproject.com/
