import graphene
from graphene import relay
from graphql_relay import from_global_id
from graphene_django import DjangoObjectType
from graphene_django.filter import DjangoFilterConnectionField
from django.db import transaction

from .models import Planet, Film, Character


class PlanetNode(DjangoObjectType):
    """
    Representa un planeta en el universo de Star Wars.
    Los planetas pueden tener múltiples películas y residentes asociados.
    """
    
    class Meta:
        model = Planet
        interfaces = (relay.Node,)
        fields = [
            'id', 'name', 'climate', 'terrain', 'population',
            'films', 'residents', 'created_at', 'updated_at'
        ]
        filter_fields = {
            'name': ['exact', 'icontains', 'istartswith'],
            'climate': ['exact', 'icontains'],
            'terrain': ['exact', 'icontains'],
        }


class FilmNode(DjangoObjectType):
    """
    Representa una película de Star Wars.
    Cada película tiene un número de episodio, director, productor y fecha de estreno.
    Puede estar asociada a múltiples planetas y personajes.
    """
    
    class Meta:
        model = Film
        interfaces = (relay.Node,)
        fields = [
            'id', 'title', 'episode_id', 'opening_crawl', 'director',
            'producer', 'release_date', 'planets', 'characters',
            'created_at', 'updated_at'
        ]
        filter_fields = {
            'title': ['exact', 'icontains', 'istartswith'],
            'director': ['exact', 'icontains'],
            'episode_id': ['exact', 'gte', 'lte'],
            'release_date': ['exact', 'gte', 'lte'],
        }


class CharacterNode(DjangoObjectType):
    """
    Representa un personaje de Star Wars.
    Cada personaje tiene características físicas, un planeta natal (homeworld)
    y puede aparecer en múltiples películas.
    """
    
    class Meta:
        model = Character
        interfaces = (relay.Node,)
        fields = [
            'id', 'name', 'birth_year', 'eye_color', 'gender',
            'hair_color', 'height', 'mass', 'skin_color',
            'homeworld', 'films', 'created_at', 'updated_at'
        ]
        filter_fields = {
            'name': ['exact', 'icontains', 'istartswith'],
            'gender': ['exact'],
            'birth_year': ['exact', 'icontains'],
            'eye_color': ['exact', 'icontains'],
        }


class PlanetInput(graphene.InputObjectType):
    name = graphene.String(required=True)
    climate = graphene.String()
    terrain = graphene.String()
    population = graphene.String()


class FilmInput(graphene.InputObjectType):
    title = graphene.String(required=True)
    episode_id = graphene.Int(required=True)
    opening_crawl = graphene.String(required=True)
    director = graphene.String(required=True)
    producer = graphene.String(required=True)
    release_date = graphene.Date(required=True)
    planet_ids = graphene.List(graphene.ID, description="Lista de IDs de planetas (Relay global IDs)")


class CharacterInput(graphene.InputObjectType):
    name = graphene.String(required=True)
    birth_year = graphene.String()
    eye_color = graphene.String()
    gender = graphene.String()
    hair_color = graphene.String()
    height = graphene.String()
    mass = graphene.String()
    skin_color = graphene.String()
    homeworld_id = graphene.ID(description="ID del planeta natal (Relay global ID)")
    film_ids = graphene.List(graphene.ID, description="Lista de IDs de películas (Relay global IDs)")


class CreatePlanet(relay.ClientIDMutation):
    
    class Input:
        planet_data = PlanetInput(required=True)
    
    planet = graphene.Field(PlanetNode)
    success = graphene.Boolean()
    message = graphene.String()

    @classmethod
    def mutate_and_get_payload(cls, root, info, planet_data):
        try:
            planet = Planet.objects.create(
                name=planet_data.name,
                climate=planet_data.climate or '',
                terrain=planet_data.terrain or '',
                population=planet_data.population or '',
            )
            return CreatePlanet(planet=planet, success=True, message="Planeta creado exitosamente")
        except Exception as e:
            return CreatePlanet(planet=None, success=False, message=str(e))


class UpdatePlanet(relay.ClientIDMutation):
    
    class Input:
        id = graphene.ID(required=True)
        planet_data = PlanetInput(required=True)
    
    planet = graphene.Field(PlanetNode)
    success = graphene.Boolean()
    message = graphene.String()

    @classmethod
    def mutate_and_get_payload(cls, root, info, id, planet_data):
        try:
            _, pk = from_global_id(id)
            planet = Planet.objects.get(pk=pk)
            
            planet.name = planet_data.name
            if planet_data.climate is not None:
                planet.climate = planet_data.climate
            if planet_data.terrain is not None:
                planet.terrain = planet_data.terrain
            if planet_data.population is not None:
                planet.population = planet_data.population
            
            planet.save()
            return UpdatePlanet(planet=planet, success=True, message="Planeta actualizado exitosamente")
        except Planet.DoesNotExist:
            return UpdatePlanet(planet=None, success=False, message="Planeta no encontrado")
        except Exception as e:
            return UpdatePlanet(planet=None, success=False, message=str(e))


class DeletePlanet(relay.ClientIDMutation):
    
    class Input:
        id = graphene.ID(required=True)
    
    success = graphene.Boolean()
    message = graphene.String()

    @classmethod
    def mutate_and_get_payload(cls, root, info, id):
        try:
            _, pk = from_global_id(id)
            planet = Planet.objects.get(pk=pk)
            planet.delete()
            return DeletePlanet(success=True, message="Planeta eliminado exitosamente")
        except Planet.DoesNotExist:
            return DeletePlanet(success=False, message="Planeta no encontrado")
        except Exception as e:
            return DeletePlanet(success=False, message=str(e))


class CreateFilm(relay.ClientIDMutation):
    
    class Input:
        film_data = FilmInput(required=True)
    
    film = graphene.Field(FilmNode)
    success = graphene.Boolean()
    message = graphene.String()

    @classmethod
    def mutate_and_get_payload(cls, root, info, film_data):
        try:
            with transaction.atomic():
                film = Film.objects.create(
                    title=film_data.title,
                    episode_id=film_data.episode_id,
                    opening_crawl=film_data.opening_crawl,
                    director=film_data.director,
                    producer=film_data.producer,
                    release_date=film_data.release_date,
                )
                
                if film_data.planet_ids:
                    planet_pks = []
                    for global_id in film_data.planet_ids:
                        _, pk = from_global_id(global_id)
                        planet_pks.append(pk)
                    planets = Planet.objects.filter(pk__in=planet_pks)
                    film.planets.set(planets)
                
                return CreateFilm(film=film, success=True, message="Película creada exitosamente")
        except Exception as e:
            return CreateFilm(film=None, success=False, message=str(e))


class UpdateFilm(relay.ClientIDMutation):
    
    class Input:
        id = graphene.ID(required=True)
        film_data = FilmInput(required=True)
    
    film = graphene.Field(FilmNode)
    success = graphene.Boolean()
    message = graphene.String()

    @classmethod
    def mutate_and_get_payload(cls, root, info, id, film_data):
        try:
            _, pk = from_global_id(id)
            film = Film.objects.get(pk=pk)
            
            with transaction.atomic():
                film.title = film_data.title
                film.episode_id = film_data.episode_id
                film.opening_crawl = film_data.opening_crawl
                film.director = film_data.director
                film.producer = film_data.producer
                film.release_date = film_data.release_date
                film.save()
                
                if film_data.planet_ids is not None:
                    planet_pks = []
                    for global_id in film_data.planet_ids:
                        _, pk_planet = from_global_id(global_id)
                        planet_pks.append(pk_planet)
                    planets = Planet.objects.filter(pk__in=planet_pks)
                    film.planets.set(planets)
                
                return UpdateFilm(film=film, success=True, message="Película actualizada exitosamente")
        except Film.DoesNotExist:
            return UpdateFilm(film=None, success=False, message="Película no encontrada")
        except Exception as e:
            return UpdateFilm(film=None, success=False, message=str(e))


class DeleteFilm(relay.ClientIDMutation):
    
    class Input:
        id = graphene.ID(required=True)
    
    success = graphene.Boolean()
    message = graphene.String()

    @classmethod
    def mutate_and_get_payload(cls, root, info, id):
        try:
            _, pk = from_global_id(id)
            film = Film.objects.get(pk=pk)
            film.delete()
            return DeleteFilm(success=True, message="Película eliminada exitosamente")
        except Film.DoesNotExist:
            return DeleteFilm(success=False, message="Película no encontrada")
        except Exception as e:
            return DeleteFilm(success=False, message=str(e))


class CreateCharacter(relay.ClientIDMutation):
    
    class Input:
        character_data = CharacterInput(required=True)
    
    character = graphene.Field(CharacterNode)
    success = graphene.Boolean()
    message = graphene.String()

    @classmethod
    def mutate_and_get_payload(cls, root, info, character_data):
        try:
            with transaction.atomic():
                homeworld = None
                if character_data.homeworld_id:
                    _, pk = from_global_id(character_data.homeworld_id)
                    homeworld = Planet.objects.get(pk=pk)
                
                character = Character.objects.create(
                    name=character_data.name,
                    birth_year=character_data.birth_year or '',
                    eye_color=character_data.eye_color or '',
                    gender=character_data.gender or 'unknown',
                    hair_color=character_data.hair_color or '',
                    height=character_data.height or '',
                    mass=character_data.mass or '',
                    skin_color=character_data.skin_color or '',
                    homeworld=homeworld,
                )
                
                if character_data.film_ids:
                    film_pks = []
                    for global_id in character_data.film_ids:
                        _, pk = from_global_id(global_id)
                        film_pks.append(pk)
                    films = Film.objects.filter(pk__in=film_pks)
                    character.films.set(films)
                
                return CreateCharacter(character=character, success=True, message="Personaje creado exitosamente")
        except Planet.DoesNotExist:
            return CreateCharacter(character=None, success=False, message="Planeta natal no encontrado")
        except Exception as e:
            return CreateCharacter(character=None, success=False, message=str(e))


class UpdateCharacter(relay.ClientIDMutation):
    
    class Input:
        id = graphene.ID(required=True)
        character_data = CharacterInput(required=True)
    
    character = graphene.Field(CharacterNode)
    success = graphene.Boolean()
    message = graphene.String()

    @classmethod
    def mutate_and_get_payload(cls, root, info, id, character_data):
        try:
            _, pk = from_global_id(id)
            character = Character.objects.get(pk=pk)
            
            with transaction.atomic():
                character.name = character_data.name
                
                if character_data.birth_year is not None:
                    character.birth_year = character_data.birth_year
                if character_data.eye_color is not None:
                    character.eye_color = character_data.eye_color
                if character_data.gender is not None:
                    character.gender = character_data.gender
                if character_data.hair_color is not None:
                    character.hair_color = character_data.hair_color
                if character_data.height is not None:
                    character.height = character_data.height
                if character_data.mass is not None:
                    character.mass = character_data.mass
                if character_data.skin_color is not None:
                    character.skin_color = character_data.skin_color
                
                if character_data.homeworld_id is not None:
                    if character_data.homeworld_id:
                        _, hw_pk = from_global_id(character_data.homeworld_id)
                        character.homeworld = Planet.objects.get(pk=hw_pk)
                    else:
                        character.homeworld = None
                
                character.save()
                
                if character_data.film_ids is not None:
                    film_pks = []
                    for global_id in character_data.film_ids:
                        _, film_pk = from_global_id(global_id)
                        film_pks.append(film_pk)
                    films = Film.objects.filter(pk__in=film_pks)
                    character.films.set(films)
                
                return UpdateCharacter(character=character, success=True, message="Personaje actualizado exitosamente")
        except Character.DoesNotExist:
            return UpdateCharacter(character=None, success=False, message="Personaje no encontrado")
        except Planet.DoesNotExist:
            return UpdateCharacter(character=None, success=False, message="Planeta natal no encontrado")
        except Exception as e:
            return UpdateCharacter(character=None, success=False, message=str(e))


class DeleteCharacter(relay.ClientIDMutation):
    
    class Input:
        id = graphene.ID(required=True)
    
    success = graphene.Boolean()
    message = graphene.String()

    @classmethod
    def mutate_and_get_payload(cls, root, info, id):
        try:
            _, pk = from_global_id(id)
            character = Character.objects.get(pk=pk)
            character.delete()
            return DeleteCharacter(success=True, message="Personaje eliminado exitosamente")
        except Character.DoesNotExist:
            return DeleteCharacter(success=False, message="Personaje no encontrado")
        except Exception as e:
            return DeleteCharacter(success=False, message=str(e))


class Query(graphene.ObjectType):
    
    node = relay.Node.Field()
    
    planet = relay.Node.Field(PlanetNode, description="Obtener un planeta por su ID")
    all_planets = DjangoFilterConnectionField(
        PlanetNode,
        description="Listar todos los planetas con filtros opcionales"
    )
    
    film = relay.Node.Field(FilmNode, description="Obtener una película por su ID")
    all_films = DjangoFilterConnectionField(
        FilmNode,
        description="Listar todas las películas con filtros opcionales"
    )
    
    character = relay.Node.Field(CharacterNode, description="Obtener un personaje por su ID")
    all_characters = DjangoFilterConnectionField(
        CharacterNode,
        description="Listar todos los personajes con filtros opcionales (incluye filtro por nombre)"
    )


class Mutation(graphene.ObjectType):
    
    create_planet = CreatePlanet.Field(description="Crear un nuevo planeta")
    update_planet = UpdatePlanet.Field(description="Actualizar un planeta existente")
    delete_planet = DeletePlanet.Field(description="Eliminar un planeta")
    
    create_film = CreateFilm.Field(description="Crear una nueva película")
    update_film = UpdateFilm.Field(description="Actualizar una película existente")
    delete_film = DeleteFilm.Field(description="Eliminar una película")
    
    create_character = CreateCharacter.Field(description="Crear un nuevo personaje")
    update_character = UpdateCharacter.Field(description="Actualizar un personaje existente")
    delete_character = DeleteCharacter.Field(description="Eliminar un personaje")


schema = graphene.Schema(query=Query, mutation=Mutation)
