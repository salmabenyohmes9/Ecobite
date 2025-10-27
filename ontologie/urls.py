from django.urls import path
from . import views

app_name = 'ontologie'

urlpatterns = [
    path('', views.index, name='index'),
    path('rdf/', views.rdf_export, name='rdf_export'),
    path('rdf/turtle/', views.rdf_turtle_export, name='rdf_turtle_export'),
    path('rdf/json-ld/', views.rdf_jsonld_export, name='rdf_jsonld_export'),
    path('sparql/', views.sparql_interface, name='sparql_interface'),
    path('sparql/endpoint/', views.sparql_endpoint, name='sparql_endpoint'),
    path('sparql/predefined/', views.predefined_queries, name='predefined_queries'),
    path('sparql/query/', views.sparql_query, name='sparql_query'),
    path('semantic/results/', views.semantic_results, name='semantic_results'),
    path('add/individual/', views.add_individual, name='add_individual'),
    path('add/food/', views.add_food, name='add_food'),
    path('api/classes/', views.api_classes, name='api_classes'),
    path('api/properties/', views.api_properties, name='api_properties'),
    path('api/individuals/', views.api_individuals, name='api_individuals'),
    path('api/classes/view/', views.api_classes_view, name='api_classes_view'),
    path('api/individuals/view/', views.api_individuals_view, name='api_individuals_view'),
    path('fuseki/', views.fuseki_management, name='fuseki_management'),
    path('fuseki/sync/', views.fuseki_sync_action, name='fuseki_sync_action'),
]
