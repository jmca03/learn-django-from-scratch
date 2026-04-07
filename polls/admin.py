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
    list_display = ('text', 'published_at', 'was_published_recently')
    list_filter = ['published_at']
    search_fields = ['text']

# Register your models here.
admin.site.register(Question, QuestionAdmin)
admin.site.register(Choice)