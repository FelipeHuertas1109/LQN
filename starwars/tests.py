import json
from datetime import date

from django.test import TestCase, Client

from .models import Planet, Film, Character


class UnitTests(TestCase):
    
    def setUp(self):
        self.planet = Planet.objects.create(
            name="Tatooine",
            climate="arid",
            terrain="desert",
            population="200000"
        )
        self.film = Film.objects.create(
            title="A New Hope",
            episode_id=4,
            opening_crawl="It is a period of civil war...",
            director="George Lucas",
            producer="Gary Kurtz",
            release_date=date(1977, 5, 25)
        )
        self.film.planets.add(self.planet)
        self.character = Character.objects.create(
            name="Luke Skywalker",
            birth_year="19BBY",
            gender="male",
            homeworld=self.planet
        )
        self.character.films.add(self.film)
    
    def test_planet_creation(self):
        self.assertEqual(self.planet.name, "Tatooine")
        self.assertEqual(str(self.planet), "Tatooine")
    
    def test_film_creation(self):
        self.assertEqual(self.film.title, "A New Hope")
        self.assertEqual(str(self.film), "Episode 4: A New Hope")
    
    def test_character_creation(self):
        self.assertEqual(self.character.name, "Luke Skywalker")
        self.assertEqual(str(self.character), "Luke Skywalker")
    
    def test_character_homeworld_relationship(self):
        self.assertEqual(self.character.homeworld, self.planet)
        self.assertIn(self.character, self.planet.residents.all())
    
    def test_film_planets_relationship(self):
        self.assertIn(self.planet, self.film.planets.all())
        self.assertIn(self.character, self.film.characters.all())


class IntegrationTests(TestCase):
    
    def setUp(self):
        self.client = Client()
    
    def _graphql(self, query):
        response = self.client.post(
            '/graphql/',
            json.dumps({'query': query}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        content = json.loads(response.content)
        if 'errors' in content:
            raise AssertionError(f"GraphQL errors: {content['errors']}")
        return content['data']
    
    def test_graphql_queries(self):
        planet = Planet.objects.create(name="Tatooine", climate="arid")
        film = Film.objects.create(
            title="A New Hope",
            episode_id=4,
            opening_crawl="It is a period of civil war...",
            director="George Lucas",
            producer="Gary Kurtz",
            release_date=date(1977, 5, 25)
        )
        film.planets.add(planet)
        character = Character.objects.create(name="Luke Skywalker", gender="male", homeworld=planet)
        character.films.add(film)
        
        data = self._graphql('''
            query {
                allCharacters(name_Icontains: "Luke") {
                    edges {
                        node {
                            name
                            films {
                                edges {
                                    node {
                                        title
                                        director
                                        planets { edges { node { name } } }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        ''')
        
        character_data = data['allCharacters']['edges'][0]['node']
        self.assertEqual(character_data['name'], "Luke Skywalker")
        self.assertEqual(character_data['films']['edges'][0]['node']['title'], "A New Hope")
        self.assertEqual(character_data['films']['edges'][0]['node']['planets']['edges'][0]['node']['name'], "Tatooine")
    
    def test_graphql_mutations(self):
        data = self._graphql('''
            mutation {
                createPlanet(input: {
                    planetData: { name: "Coruscant", climate: "temperate" }
                }) {
                    planet { id name }
                    success
                }
            }
        ''')
        self.assertTrue(data['createPlanet']['success'])
        planet_id = data['createPlanet']['planet']['id']
        
        data = self._graphql(f'''
            mutation {{
                createFilm(input: {{
                    filmData: {{
                        title: "Revenge of the Sith"
                        episodeId: 3
                        openingCrawl: "War!"
                        director: "George Lucas"
                        producer: "Rick McCallum"
                        releaseDate: "2005-05-19"
                        planetIds: ["{planet_id}"]
                    }}
                }}) {{
                    film {{ id title }}
                    success
                }}
            }}
        ''')
        self.assertTrue(data['createFilm']['success'])
        film_id = data['createFilm']['film']['id']
        
        data = self._graphql(f'''
            mutation {{
                createCharacter(input: {{
                    characterData: {{
                        name: "Anakin Skywalker"
                        gender: "male"
                        homeworldId: "{planet_id}"
                        filmIds: ["{film_id}"]
                    }}
                }}) {{
                    character {{
                        name
                        homeworld {{ name }}
                        films {{ edges {{ node {{ title }} }} }}
                    }}
                    success
                }}
            }}
        ''')
        self.assertTrue(data['createCharacter']['success'])
        self.assertEqual(data['createCharacter']['character']['name'], "Anakin Skywalker")
        self.assertEqual(data['createCharacter']['character']['homeworld']['name'], "Coruscant")
