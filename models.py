from django.conf import settings
from django.db import models


class Artesania(models.Model):
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField()
    tecnica = models.CharField("Técnica / material", max_length=150, blank=True)
    comunidad = models.CharField("Comunidad donde se elabora", max_length=120, blank=True)
    imagen = models.ImageField(upload_to="artesanias/", blank=True)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden", "nombre"]
        verbose_name_plural = "Artesanías"

    def __str__(self):
        return self.nombre


class ImagenArtesania(models.Model):
    artesania = models.ForeignKey(Artesania, on_delete=models.CASCADE, related_name="galeria")
    imagen = models.ImageField(upload_to="artesanias/galeria/")
    pie = models.CharField(max_length=150, blank=True)

    class Meta:
        verbose_name = "Imagen de artesanía"
        verbose_name_plural = "Galería de artesanía"


class Tradicion(models.Model):
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField()
    fecha = models.CharField("Fecha o temporada", max_length=100, blank=True)
    comunidades = models.TextField("Comunidades donde se celebra", blank=True)
    imagen = models.ImageField(upload_to="tradiciones/", blank=True)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden", "nombre"]
        verbose_name = "Tradición"
        verbose_name_plural = "Tradiciones"

    def __str__(self):
        return self.nombre


class ImagenTradicion(models.Model):
    tradicion = models.ForeignKey(
        Tradicion,
        on_delete=models.CASCADE,
        related_name="galeria",
    )
    imagen = models.ImageField(upload_to="tradiciones/galeria/")
    pie = models.CharField(max_length=150, blank=True)

    class Meta:
        verbose_name = "Imagen de tradición"
        verbose_name_plural = "Galería de la tradición"


class ElementoCultural(models.Model):
    titulo = models.CharField(max_length=120)
    descripcion = models.TextField()
    imagen = models.ImageField(upload_to="cultura/", blank=True)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden", "titulo"]
        verbose_name = "Elemento cultural"
        verbose_name_plural = "Cultura"

    def __str__(self):
        return self.titulo


class Platillo(models.Model):
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField()
    ingredientes = models.CharField(max_length=250, blank=True)
    imagen = models.ImageField(upload_to="gastronomia/", blank=True)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden", "nombre"]
        verbose_name_plural = "Gastronomía"

    def __str__(self):
        return self.nombre


class ImagenPlatillo(models.Model):
    platillo = models.ForeignKey(
        Platillo,
        on_delete=models.CASCADE,
        related_name="galeria",
    )
    imagen = models.ImageField(upload_to="gastronomia/galeria/")
    pie = models.CharField(max_length=150, blank=True)

    class Meta:
        verbose_name = "Imagen de platillo"
        verbose_name_plural = "Galería del platillo"


class LugarTuristico(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField()
    como_llegar = models.TextField(blank=True)
    latitud = models.DecimalField(max_digits=9, decimal_places=6)
    longitud = models.DecimalField(max_digits=9, decimal_places=6)
    imagen = models.ImageField("Imagen de portada", upload_to="lugares/", blank=True)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["orden", "nombre"]
        verbose_name = "Lugar turístico"
        verbose_name_plural = "Lugares turísticos"

    def __str__(self):
        return self.nombre


class ImagenLugar(models.Model):
    lugar = models.ForeignKey(LugarTuristico, on_delete=models.CASCADE, related_name="galeria")
    imagen = models.ImageField(upload_to="lugares/galeria/")
    pie = models.CharField(max_length=150, blank=True)

    class Meta:
        verbose_name = "Imagen de lugar"
        verbose_name_plural = "Galería del lugar"


class Contacto(models.Model):
    nombre = models.CharField(max_length=120)
    correo = models.EmailField()
    telefono = models.CharField(max_length=20, blank=True)
    mensaje = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha"]
        verbose_name_plural = "Contactos"

    def __str__(self):
        return f"{self.nombre} ({self.fecha:%d/%m/%Y})"


class RegistroInicioSesion(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="registros_inicio_sesion",
    )
    nombre_usuario = models.CharField(max_length=150)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha"]
        verbose_name = "Registro de inicio de sesión"
        verbose_name_plural = "Registros de inicio de sesión"

    def __str__(self):
        return f"{self.nombre_usuario} · {self.fecha:%d/%m/%Y %H:%M}"
