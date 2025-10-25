from django.urls import path
from . import views

app_name = 'ontologie'

urlpatterns = [
    path('', views.index, name='index'),
    path('rdf/', views.rdf_export, name='rdf_export'),
    path('rdf/turtle/', views.rdf_turtle_export, name='rdf_turtle_export'),
    path('rdf/json-ld/', views.rdf_jsonld_export, name='rdf_jsonld_export'),
    path('sparql/endpoint/', views.sparql_endpoint, name='sparql_endpoint'),
    path('sparql/predefined/', views.predefined_queries, name='predefined_queries'),
    path('sparql/insert/', views.sparql_insert_view, name='sparql_insert'),
    path('mapping/', views.mapping_view, name='mapping'),
    path('validation/', views.semantic_validation, name='semantic_validation'),
    path('api/classes/', views.api_classes, name='api_classes'),
    path('api/properties/', views.api_properties, name='api_properties'),
    path('api/individuals/', views.api_individuals, name='api_individuals'),
]
