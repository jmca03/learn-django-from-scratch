from django.urls import path

from polls import views
from polls.views import IndexView, QuestionListView

# Set the namespace of the polls' app
app_name = 'polls'
urlpatterns = [
    # Using the GenericView class but uses the default template names
    path('', QuestionListView.as_view(), name='index'),
    path('<int:pk>/', views.QuestionDetailView.as_view(), name='detail'),
    path('<int:pk>/results/', views.PollResultsView.as_view(), name='results'),
    path('<int:question_id>/vote/', views.vote, name='vote'),

    # Using the traditional function-based views
    path('v1/', views.index, name='v1_index'),
    path('v1/<int:question_id>/', views.detail, name='v1_detail'),
    path('v1/<int:question_id>/results/', views.results, name='v1_results'),
    path('v1/<int:question_id>/vote/', views.vote, name='v1_vote'),

    # Using the GenericView class
    path('v2/', IndexView.as_view(), name='v2_index'),
    path('v2/<int:pk>/', views.DetailView.as_view(), name='v2_detail'),
    path('v2/<int:pk>/results/', views.ResultsView.as_view(), name='v2_results'),
]