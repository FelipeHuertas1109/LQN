from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods


def graphql_schema_to_openapi():
    openapi_spec = {
        "openapi": "3.0.3",
        "info": {
            "title": "Star Wars GraphQL API",
            "description": "API GraphQL para gestionar planetas, películas y personajes de Star Wars",
            "version": "1.0.0",
            "contact": {
                "name": "API Support"
            }
        },
        "servers": [
            {
                "url": "http://localhost:8000",
                "description": "Servidor de desarrollo"
            }
        ],
        "paths": {
            "/graphql/": {
                "post": {
                    "summary": "GraphQL Endpoint",
                    "description": "Endpoint principal para todas las consultas y mutaciones GraphQL",
                    "operationId": "graphql",
                    "tags": ["GraphQL"],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["query"],
                                    "properties": {
                                        "query": {
                                            "type": "string",
                                            "description": "Consulta GraphQL",
                                            "example": "query { allPlanets { edges { node { id name } } } }"
                                        },
                                        "variables": {
                                            "type": "object",
                                            "description": "Variables para la consulta",
                                            "additionalProperties": True
                                        },
                                        "operationName": {
                                            "type": "string",
                                            "description": "Nombre de la operación"
                                        }
                                    }
                                },
                                "examples": {
                                    "query_planets": {
                                        "summary": "Consultar planetas",
                                        "value": {
                                            "query": "query { allPlanets { edges { node { id name climate } } } }"
                                        }
                                    },
                                    "query_characters": {
                                        "summary": "Consultar personajes",
                                        "value": {
                                            "query": "query { allCharacters(name_Icontains: \"Luke\") { edges { node { id name homeworld { name } } } } }"
                                        }
                                    },
                                    "mutation_create_planet": {
                                        "summary": "Crear planeta",
                                        "value": {
                                            "query": "mutation { createPlanet(input: { planetData: { name: \"Coruscant\", climate: \"temperate\" } }) { planet { id name } success } }"
                                        }
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Respuesta exitosa",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "data": {
                                                "type": "object",
                                                "description": "Datos de la respuesta GraphQL"
                                            },
                                            "errors": {
                                                "type": "array",
                                                "items": {
                                                    "type": "object",
                                                    "properties": {
                                                        "message": {"type": "string"},
                                                        "locations": {"type": "array"},
                                                        "path": {"type": "array"}
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        },
                        "400": {
                            "description": "Error en la solicitud"
                        }
                    }
                }
            }
        },
        "components": {
            "schemas": {
                "Planet": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string", "description": "ID global de Relay"},
                        "name": {"type": "string"},
                        "climate": {"type": "string"},
                        "terrain": {"type": "string"},
                        "population": {"type": "string"},
                        "createdAt": {"type": "string", "format": "date-time"},
                        "updatedAt": {"type": "string", "format": "date-time"}
                    }
                },
                "Film": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string"},
                        "title": {"type": "string"},
                        "episodeId": {"type": "integer"},
                        "openingCrawl": {"type": "string"},
                        "director": {"type": "string"},
                        "producer": {"type": "string"},
                        "releaseDate": {"type": "string", "format": "date"},
                        "createdAt": {"type": "string", "format": "date-time"},
                        "updatedAt": {"type": "string", "format": "date-time"}
                    }
                },
                "Character": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string"},
                        "name": {"type": "string"},
                        "birthYear": {"type": "string"},
                        "eyeColor": {"type": "string"},
                        "gender": {"type": "string"},
                        "hairColor": {"type": "string"},
                        "height": {"type": "string"},
                        "mass": {"type": "string"},
                        "skinColor": {"type": "string"},
                        "createdAt": {"type": "string", "format": "date-time"},
                        "updatedAt": {"type": "string", "format": "date-time"}
                    }
                }
            }
        },
        "tags": [
            {
                "name": "GraphQL",
                "description": "Operaciones GraphQL para consultas y mutaciones"
            }
        ]
    }
    
    return openapi_spec


@csrf_exempt
@require_http_methods(["GET"])
def graphql_openapi_schema(request):
    openapi_spec = graphql_schema_to_openapi()
    return JsonResponse(openapi_spec, json_dumps_params={'indent': 2})
