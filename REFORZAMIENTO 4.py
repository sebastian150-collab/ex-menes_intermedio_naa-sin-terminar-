INSTALLED_APPS = [
    # ... tus apps existentes (incluyendo tu app de cine) ...
    "rest_framework",
    "rest_framework_simplejwt",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
}
from rest_framework import serializers
from .models import Pelicula, Funcion, Entrada, SnackCompra


class PeliculaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pelicula
        fields = ["id", "titulo", "genero", "duracion", "clasificacion"]


class FuncionSerializer(serializers.ModelSerializer):
    pelicula_titulo = serializers.CharField(source="pelicula.titulo", read_only=True)
    sala_nombre = serializers.CharField(source="sala.nombre", read_only=True)

    class Meta:
        model = Funcion
        fields = [
            "id",
            "pelicula",
            "pelicula_titulo",
            "sala",
            "sala_nombre",
            "fecha_hora",
            "precio",
            "activa",
        ]


class EntradaSerializer(serializers.ModelSerializer):
    # Recibe el ID de la función al registrar (POST)
    funcion = serializers.PrimaryKeyRelatedField(queryset=Funcion.objects.all())
    # Expone el detalle anidado (incluyendo película y sala) solo en lectura
    funcion_detalle = FuncionSerializer(source="funcion", read_only=True)

    class Meta:
        model = Entrada
        fields = [
            "id",
            "funcion",
            "funcion_detalle",
            "asiento",
            "vendido",
            "fecha_compra",
        ]


class SnackCompraSerializer(serializers.ModelSerializer):
    class Meta:
        model = SnackCompra
        fields = ["id", "entrada", "producto", "cantidad", "precio_total"]


class PeliculaTopVendidaSerializer(serializers.Serializer):
    titulo = serializers.CharField()
    genero = serializers.CharField()
    total_entradas_vendidas = serializers.IntegerField()
    from decimal import Decimal, InvalidOperation
from django.db.models import Count, F, Q
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Pelicula, Funcion, Entrada, SnackCompra
from .serializers import (
    PeliculaSerializer,
    FuncionSerializer,
    EntradaSerializer,
    SnackCompraSerializer,
    PeliculaTopVendidaSerializer,
)


class PeliculaListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = PeliculaSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Pelicula.objects.all().order_by("id")
        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(titulo__icontains=search)
        return queryset


class PeliculaRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Pelicula.objects.all()
    serializer_class = PeliculaSerializer
    permission_classes = [IsAuthenticated]


class EntradaListCreateAPIView(generics.ListCreateAPIView):
    queryset = Entrada.objects.select_related(
        "funcion", "funcion__pelicula", "funcion__sala"
    ).all()
    serializer_class = EntradaSerializer
    permission_classes = [IsAuthenticated]


class SnackCompraListAPIView(generics.ListAPIView):
    serializer_class = SnackCompraSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = SnackCompra.objects.select_related("entrada").all()
        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(producto__icontains=search)
        return queryset


class PeliculasTopVendidasAPIView(generics.ListAPIView):
    serializer_class = PeliculaTopVendidaSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Pelicula.objects.filter(funcion__entrada__vendido=True)
            .annotate(
                total_entradas_vendidas=Count(
                    "funcion__entrada",
                    filter=Q(funcion__entrada__vendido=True),
                )
            )
            .filter(total_entradas_vendidas__gt=0)
            .values("titulo", "genero", "total_entradas_vendidas")
            .order_by("-total_entradas_vendidas")
        )


# Ejercicio opcional: actualización masiva con F expressions
class ActualizarPreciosFuncionesAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        raw_incremento = request.data.get("incremento")
        try:
            incremento = Decimal(str(raw_incremento))
        except (InvalidOperation, TypeError, ValueError):
            return Response(
                {"detail": "Debe enviar un incremento decimal positivo."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if incremento <= Decimal("0.00"):
            return Response(
                {"detail": "El incremento debe ser mayor que 0."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ahora = timezone.now()
        actualizadas = Funcion.objects.filter(
            activa=True,
            fecha_hora__gt=ahora,
            entrada__isnull=True,
        ).update(precio=F("precio") + incremento)

        return Response(
            {"funciones_actualizadas": actualizadas},
            status=status.HTTP_200_OK,
        )
    from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (
    PeliculaListCreateAPIView,
    PeliculaRetrieveUpdateDestroyAPIView,
    EntradaListCreateAPIView,
    SnackCompraListAPIView,
    PeliculasTopVendidasAPIView,
    ActualizarPreciosFuncionesAPIView,
)

urlpatterns = [
    # JWT
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # Películas
    path("api/peliculas/", PeliculaListCreateAPIView.as_view(), name="api-peliculas-list-create"),
    path("api/peliculas/<int:pk>/", PeliculaRetrieveUpdateDestroyAPIView.as_view(), name="api-peliculas-detail"),
    path("api/peliculas/top-vendidas/", PeliculasTopVendidasAPIView.as_view(), name="api-peliculas-top-vendidas"),

    # Entradas y snacks
    path("api/entradas/", EntradaListCreateAPIView.as_view(), name="api-entradas-list-create"),
    path("api/snacks/", SnackCompraListAPIView.as_view(), name="api-snacks-list"),

    # Opcional: actualización masiva con F()
    path("api/funciones/actualizar-precios/", ActualizarPreciosFuncionesAPIView.as_view(), name="api-funciones-actualizar-precios"),
]