from django.urls import path, re_path
from . import views

urlpatterns = [
    # POST /strings and GET /strings
    path('strings', views.StringListCreateView.as_view(), name='string-list-create'),
    
    # for the NLP endpoint
    path('strings/filter-by-natural-language', 
         views.StringNaturalLanguageFilterView.as_view(), 
         name='string-nlp-filter'),
    
    # GET /strings/{string_value} and DELETE /strings/{string_value}
    re_path(r'^strings/(?P<string_value>.*)$', views.StringDetailView.as_view(), name='string-detail'),
]