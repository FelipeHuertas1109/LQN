from django.db import models


class Planet(models.Model):
    
    name = models.CharField(max_length=100, unique=True, verbose_name="Nombre")
    climate = models.CharField(max_length=100, blank=True, verbose_name="Clima")
    terrain = models.CharField(max_length=100, blank=True, verbose_name="Terreno")
    population = models.CharField(max_length=50, blank=True, verbose_name="Población")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Planeta"
        verbose_name_plural = "Planetas"
        ordering = ['name']

    def __str__(self):
        return self.name


class Film(models.Model):
    
    title = models.CharField(max_length=200, unique=True, verbose_name="Título")
    episode_id = models.PositiveIntegerField(
        unique=True, 
        verbose_name="Número de episodio"
    )
    opening_crawl = models.TextField(verbose_name="Texto de apertura")
    director = models.CharField(max_length=100, verbose_name="Director")
    producer = models.CharField(max_length=200, verbose_name="Productores")
    release_date = models.DateField(verbose_name="Fecha de estreno")
    planets = models.ManyToManyField(
        Planet, 
        related_name='films',
        blank=True,
        verbose_name="Planetas"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Película"
        verbose_name_plural = "Películas"
        ordering = ['episode_id']

    def __str__(self):
        return f"Episode {self.episode_id}: {self.title}"


class Character(models.Model):
    
    GENDER_CHOICES = [
        ('male', 'Masculino'),
        ('female', 'Femenino'),
        ('n/a', 'N/A'),
        ('unknown', 'Desconocido'),
    ]
    
    name = models.CharField(max_length=100, unique=True, verbose_name="Nombre")
    birth_year = models.CharField(max_length=20, blank=True, verbose_name="Año de nacimiento")
    eye_color = models.CharField(max_length=50, blank=True, verbose_name="Color de ojos")
    gender = models.CharField(
        max_length=20, 
        choices=GENDER_CHOICES, 
        default='unknown',
        verbose_name="Género"
    )
    hair_color = models.CharField(max_length=50, blank=True, verbose_name="Color de cabello")
    height = models.CharField(max_length=20, blank=True, verbose_name="Altura")
    mass = models.CharField(max_length=20, blank=True, verbose_name="Masa")
    skin_color = models.CharField(max_length=50, blank=True, verbose_name="Color de piel")
    homeworld = models.ForeignKey(
        Planet,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='residents',
        verbose_name="Planeta natal"
    )
    films = models.ManyToManyField(
        Film,
        related_name='characters',
        blank=True,
        verbose_name="Películas"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Personaje"
        verbose_name_plural = "Personajes"
        ordering = ['name']

    def __str__(self):
        return self.name
