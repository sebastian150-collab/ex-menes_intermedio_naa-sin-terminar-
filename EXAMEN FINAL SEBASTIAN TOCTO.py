INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework_simplejwt",
    "restaurante",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
}
from django.db import models


class Mesero(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    edad = models.PositiveIntegerField()
    nacionalidad = models.CharField(max_length=60, default="Peruana")
    telefono = models.CharField(max_length=20, blank=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombre} {self.apellido}"


class Plato(models.Model):
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=8, decimal_places=2)
    disponible = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nombre} (S/ {self.precio})"
        from rest_framework import serializers
from .models import Mesero, Plato


class MeseroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mesero
        fields = [
            "id",
            "nombre",
            "apellido",
            "edad",
            "nacionalidad",
            "telefono",
            "activo",
        ]


class PlatoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plato
        fields = ["id", "nombre", "descripcion", "precio", "disponible"]
        from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Mesero, Plato
from .serializers import MeseroSerializer, PlatoSerializer

@api_view(["GET"])
@permission_classes([AllowAny])
def api_meseros_mayores_25(request):
    meseros = Mesero.objects.filter(edad__gt=25).order_by("edad", "id")
    serializer = MeseroSerializer(meseros, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(["GET"])
@permission_classes([AllowAny])
def api_platos_caros(request):
    platos = Plato.objects.filter(precio__gte=50).order_by("-precio", "id")
    serializer = PlatoSerializer(platos, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def api_meseros_create(request):
    serializer = MeseroSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(["GET", "PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def api_mesero_detail(request, pk):
    mesero = get_object_or_404(Mesero, pk=pk)

    if request.method == "GET":
        serializer = MeseroSerializer(mesero)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if request.method == "PUT":
        serializer = MeseroSerializer(mesero, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    mesero.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("", include("restaurante.urls")),
]
from django.urls import path
from . import api_views, views

urlpatterns = [
    path("api/meseros/mayores-25/", api_views.api_meseros_mayores_25, name="api_meseros_mayores_25"),
    path("api/platos/precio-50-mas/", api_views.api_platos_caros, name="api_platos_caros"),
    path("api/meseros/", api_views.api_meseros_create, name="api_meseros_create"),
    path("api/meseros/<int:pk>/", api_views.api_mesero_detail, name="api_mesero_detail"),
    path("meseros/", views.mesero_list_peru, name="mesero_list_peru"),
    path("meseros/nuevo/", views.mesero_create, name="mesero_create"),
    path("meseros/<int:pk>/editar/", views.mesero_update, name="mesero_update"),
    path("meseros/<int:pk>/eliminar/", views.mesero_delete, name="mesero_delete"),
]
from django import forms
from .models import Mesero


class MeseroForm(forms.ModelForm):
    class Meta:
        model = Mesero
        fields = ["nombre", "apellido", "edad", "nacionalidad", "telefono", "activo"]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "apellido": forms.TextInput(attrs={"class": "form-control"}),
            "edad": forms.NumberInput(attrs={"class": "form-control", "min": 18}),
            "nacionalidad": forms.TextInput(attrs={"class": "form-control"}),
            "telefono": forms.TextInput(attrs={"class": "form-control"}),
            "activo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import MeseroForm
from .models import Mesero


def mesero_list_peru(request):
    meseros = Mesero.objects.filter(
        Q(nacionalidad__iexact="peruana") | Q(nacionalidad__iexact="peru") | Q(nacionalidad__iexact="perú")
    ).order_by("apellido", "nombre")
    return render(request, "restaurante/mesero_list.html", {"meseros": meseros})


def mesero_create(request):
    if request.method == "POST":
        form = MeseroForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("mesero_list_peru")
    else:
        form = MeseroForm(initial={"nacionalidad": "Peruana"})
    return render(request, "restaurante/mesero_form.html", {"form": form, "titulo": "Registrar Mesero"})


def mesero_update(request, pk):
    mesero = get_object_or_404(Mesero, pk=pk)
    if request.method == "POST":
        form = MeseroForm(request.POST, instance=mesero)
        if form.is_valid():
            form.save()
            return redirect("mesero_list_peru")
    else:
        form = MeseroForm(instance=mesero)
    return render(request, "restaurante/mesero_form.html", {"form": form, "titulo": "Editar Mesero"})


def mesero_delete(request, pk):
    mesero = get_object_or_404(Mesero, pk=pk)
    if request.method == "POST":
        mesero.delete()
        return redirect("mesero_list_peru")
    return render(request, "restaurante/mesero_confirm_delete.html", {"mesero": mesero})