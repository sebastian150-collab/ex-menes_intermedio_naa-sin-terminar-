from decimal import Decimal
from django.db.models import Q
from django.shortcuts import render
from .models import Pedido, Plato


def estadisticas_pedidos(request):
    platos_caros = Plato.objects.filter(precio__gt=Decimal("20.00")).order_by("-precio")
    pedidos_peruanos = (
        Pedido.objects.select_related("mesero", "plato")
        .filter(
            Q(mesero__nacionalidad__iexact="peruana")
            | Q(mesero__nacionalidad__iexact="peruano")
            | Q(mesero__nacionalidad__iexact="perú")
            | Q(mesero__nacionalidad__iexact="peru")
        )
        .order_by("-fecha")
    )
    total_pedidos = Pedido.objects.count()

    context = {
        "platos_caros": platos_caros,
        "pedidos_peruanos": pedidos_peruanos,
        "total_pedidos": total_pedidos,
        "total_platos_caros": platos_caros.count(),
    }
    return render(request, "estadisticas_pedidos.html", context)
  from django.views.generic import ListView
from .models import Pedido


class PedidoListView(ListView):
    model = Pedido
    template_name = "pedidos_list.html"
    context_object_name = "pedidos"

    def get_queryset(self):
        return (
            Pedido.objects.select_related("mesero", "plato")
            .order_by("-fecha", "-id")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_pedidos"] = self.get_queryset().count()
        return context
      from django.urls import path
from .views import PedidoListView, estadisticas_pedidos

urlpatterns = [
    path("pedidos/estadisticas/", estadisticas_pedidos, name="estadisticas_pedidos"),
    path("pedidos/", PedidoListView.as_view(), name="pedido_list")