from django.contrib import admin
from .models import Planet, Film, Character


@admin.register(Planet)
class PlanetAdmin(admin.ModelAdmin):
    list_display = ['name', 'climate', 'terrain', 'population', 'created_at']
    search_fields = ['name', 'climate', 'terrain']
    list_filter = ['climate', 'terrain']
    ordering = ['name']


@admin.register(Film)
class FilmAdmin(admin.ModelAdmin):
    list_display = ['title', 'episode_id', 'director', 'release_date', 'created_at']
    search_fields = ['title', 'director', 'producer']
    list_filter = ['director', 'release_date']
    filter_horizontal = ['planets']
    ordering = ['episode_id']


@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
    list_display = ['name', 'gender', 'birth_year', 'homeworld', 'created_at']
    search_fields = ['name', 'birth_year']
    list_filter = ['gender', 'homeworld']
    filter_horizontal = ['films']
    ordering = ['name']
