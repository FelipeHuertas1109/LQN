"""
URL configuration for LQN project.
"""
from django.contrib import admin
from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from graphene_django.views import GraphQLView
from starwars.swagger_view import swagger_ui_view
from starwars.graphql_docs import graphql_openapi_schema


urlpatterns = [
    path('admin/', admin.site.urls),
    path('graphql/', csrf_exempt(GraphQLView.as_view(graphiql=True)), name='graphql'),
    path('swagger/', swagger_ui_view, name='swagger-ui'),
    path('swagger/openapi.json', graphql_openapi_schema, name='openapi-schema'),
]
