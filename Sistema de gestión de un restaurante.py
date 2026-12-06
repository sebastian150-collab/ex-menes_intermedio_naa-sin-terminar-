INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "gestion",]
    DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "bd_restaurant_app_naa",
        "USER": "postgres",
        "PASSWORD": "tu_password_postgres",
        "HOST": "localhost",
        "PORT": "5432",}}
        from django.core.validators import MinValueValidator
from django.db import models


class Mesero(models.Model):
    nombre = models.CharField(max_length=100)
    nacionalidad = models.CharField(max_length=50)
    edad = models.PositiveIntegerField(validators=[MinValueValidator(18)])

    def __str__(self):
        return f"{self.nombre} ({self.nacionalidad})"


class Plato(models.Model):
    nombre = models.CharField(max_length=100)
    precio = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"{self.nombre} - S/ {self.precio:.2f}"


class Comensal(models.Model):
    nombre = models.CharField(max_length=50)
    apellido = models.CharField(max_length=100)
    dni = models.CharField(max_length=8, unique=True)

    def __str__(self):
        return f"{self.nombre} {self.apellido} (DNI: {self.dni})"


class Pedido(models.Model):
    fecha = models.DateField()
    comensal = models.ForeignKey(
        Comensal,
        on_delete=models.CASCADE,
        related_name="pedidos",
    )
    mesero = models.ForeignKey(
        Mesero,
        on_delete=models.PROTECT,
        related_name="pedidos",
    )
    plato = models.ForeignKey(
        Plato,
        on_delete=models.PROTECT,
        related_name="pedidos",
    )

    def __str__(self):
        return f"Pedido #{self.pk} | {self.fecha} | {self.comensal} -> {self.plato.nombre}"
    