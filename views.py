import unicodedata
from urllib.parse import quote_plus, urlencode

from django.conf import settings
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import ContactoForm, CrearCuentaForm, InicioSesionForm
from .models import (Artesania, Tradicion, ElementoCultural, Platillo, LugarTuristico)


UBICACIONES_CATEGORIAS = {
    "comunidades": {
        "titulo": "Comunidades",
        "lugares": (
            "San Felipe Santiago",
            "San Pablo Malacatepec",
            "Vare Chiquichuca",
            "San Ildefonso",
            "Loma de Juárez",
            "Los Berros",
            "El Jacal",
        ),
    },
    "bosques": {
        "titulo": "Bosques y áreas naturales",
        "lugares": (
            "Parque Nacional Bosencheve",
            "Cerro Pelón",
            "Lagunas del Carmen",
            "Laguna Verde",
            "Sierra de San Miguel",
            "Cerro Los Venados",
            "Parque Ecoturístico Salitre del Cerro",
        ),
    },
    "unidades_deportivas": {
        "titulo": "Unidades deportivas",
        "lugares": (
            "Deportivo San José Villa de Allende",
            "Buscar otras unidades deportivas de Villa de Allende",
        ),
    },
}

CONSULTAS_UBICACIONES = {
    "Deportivo San José Villa de Allende": "19.3725595,-100.1462275",
    "Buscar otras unidades deportivas de Villa de Allende": (
        "unidades deportivas, Villa de Allende, Estado de México"
    ),
}


def consulta_ubicacion(lugar):
    nombre = lugar.nombre.casefold()
    if "plaza principal" in nombre:
        return "19.3733575,-100.1489655"
    if "plaza de toros" in nombre:
        return (
            "Plaza de Toros, Acercamiento Nacional 253, 51000, "
            "San José Villa de Allende, Estado de México"
        )
    if "unidad deportiva" in nombre:
        return "19.3725595,-100.1462275"

    latitud = float(lugar.latitud)
    longitud = float(lugar.longitud)
    if abs(latitud) > 1 and abs(longitud) > 1:
        return f"{latitud},{longitud}"
    return f"{lugar.nombre}, Villa de Allende, Estado de México"


def url_seleccion_mapa(**parametros):
    return f"{reverse('mapa')}?{urlencode(parametros)}"


def tarjetas_con_ubicaciones(lugares):
    tarjetas = []
    for lugar in lugares:
        nombre = lugar.nombre.casefold()
        if "comunidad" in nombre:
            url = url_seleccion_mapa(categoria="comunidades")
            boton = "Ver ubicaciones"
        elif "bosque" in nombre or "natural" in nombre:
            url = url_seleccion_mapa(categoria="bosques")
            boton = "Ver ubicaciones"
        else:
            url = url_seleccion_mapa(ubicacion=consulta_ubicacion(lugar))
            boton = "Ver ubicación"
        tarjetas.append({
            "lugar": lugar,
            "url": url,
            "boton": boton,
        })
    return tarjetas


def opciones_ubicaciones(datos):
    return [
        {
            "nombre": nombre,
            "consulta": CONSULTAS_UBICACIONES.get(
                nombre,
                f"{nombre}, Villa de Allende, Estado de México",
            ),
        }
        for nombre in datos["lugares"]
    ]


def listas_ubicaciones():
    return [
        {
            "categoria": categoria,
            "titulo": datos["titulo"],
            "lugares": opciones_ubicaciones(datos),
        }
        for categoria, datos in UBICACIONES_CATEGORIAS.items()
    ]


def iniciar_sesion(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    form = InicioSesionForm(
        request.POST if request.method == "POST" else None,
        request=request,
    )
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        siguiente = request.POST.get("next") or request.GET.get("next")
        if siguiente and url_has_allowed_host_and_scheme(
            siguiente,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(siguiente)
        return redirect("inicio")

    return render(request, "sitio/acceso.html", {
        "form": form,
        "next": request.POST.get("next") or request.GET.get("next", ""),
    })


def crear_cuenta(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    form = CrearCuentaForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Tu cuenta fue creada. Ya puedes iniciar sesión.")
        return redirect("login")

    return render(request, "sitio/crear_cuenta.html", {"form": form})


@require_POST
def cerrar_sesion(request):
    logout(request)
    return redirect("login")


@login_required(login_url="login")
def inicio(request):
    return render(request, "sitio/inicio.html")


@login_required(login_url="login")
def artesanias(request):
    return render(request, "sitio/artesanias.html", {"artesanias": Artesania.objects.all()})


@login_required(login_url="login")
def artesania_detalle(request, pk):
    obj = get_object_or_404(Artesania, pk=pk)
    return render(request, "sitio/artesania_detalle.html", {"obj": obj})


@login_required(login_url="login")
def tradiciones(request):
    return render(request, "sitio/tradiciones.html", {"tradiciones": Tradicion.objects.all()})

@login_required(login_url="login")
def tradiciones_detalle(request, pk):
    obj = get_object_or_404(Tradicion, pk=pk)
    return render(request, "sitio/tradiciones_detalle.html", {"obj": obj})


@login_required(login_url="login")
def cultura(request):
    return render(request, "sitio/cultura.html", {"elementos": ElementoCultural.objects.all()})


@login_required(login_url="login")
def gastronomia(request):
    return render(request, "sitio/gastronomia.html", {"platillos": Platillo.objects.all()})


@login_required(login_url="login")
def platillo_detalle(request, pk):
    obj = get_object_or_404(Platillo, pk=pk)
    return render(request, "sitio/platillo_detalle.html", {"obj": obj})


@login_required(login_url="login")
def lugares(request):
    lugares = LugarTuristico.objects.all()
    busqueda = request.GET.get("q", "").strip()
    busqueda_traducida = request.GET.get("q_original", "").strip()

    if busqueda:
        filtro_busqueda = (
            Q(nombre__icontains=busqueda) |
            Q(descripcion__icontains=busqueda)
        )
        if busqueda_traducida and busqueda_traducida.casefold() != busqueda.casefold():
            filtro_busqueda |= (
                Q(nombre__icontains=busqueda_traducida) |
                Q(descripcion__icontains=busqueda_traducida)
            )

            def normalizar(texto):
                texto = unicodedata.normalize("NFD", texto.casefold())
                return "".join(
                    caracter for caracter in texto
                    if not unicodedata.combining(caracter) and caracter.isalnum()
                )

            termino_normalizado = normalizar(busqueda_traducida)
            coincidencias_normalizadas = [
                lugar.pk
                for lugar in LugarTuristico.objects.only("pk", "nombre", "descripcion")
                if termino_normalizado and (
                    termino_normalizado in normalizar(lugar.nombre)
                    or termino_normalizado in normalizar(lugar.descripcion)
                )
            ]
            filtro_busqueda |= Q(pk__in=coincidencias_normalizadas)

        lugares = lugares.filter(filtro_busqueda)

    return render(request, "sitio/lugares.html", {
        "tarjetas_lugares": tarjetas_con_ubicaciones(lugares),
        "busqueda": busqueda,
    })


@login_required(login_url="login")
def lugar_detalle(request, pk):
    lugar = get_object_or_404(LugarTuristico, pk=pk)
    return render(request, "sitio/lugar_detalle.html",
                  {"lugar": lugar, "maps_key": settings.GOOGLE_MAPS_API_KEY})


@login_required(login_url="login")
def mapa(request):
    ubicacion_actual = request.GET.get("ubicacion", "").strip()
    categoria_activa = request.GET.get("categoria", "")
    if categoria_activa not in UBICACIONES_CATEGORIAS:
        categoria_activa = ""
    if not ubicacion_actual:
        ubicacion_actual = "Villa de Allende, Estado de México"

    lugares_registrados = [
        lugar for lugar in LugarTuristico.objects.all()
        if "comunidad" not in lugar.nombre.casefold()
        and "bosque" not in lugar.nombre.casefold()
        and "natural" not in lugar.nombre.casefold()
        and "unidad deportiva" not in lugar.nombre.casefold()
    ]
    return render(request, "sitio/mapa.html", {
        "ubicaciones_categorias": listas_ubicaciones(),
        "categoria_activa": categoria_activa,
        "ubicacion_actual": ubicacion_actual,
        "mapa_url": (
            f"https://www.google.com/maps?q={quote_plus(ubicacion_actual)}"
            "&z=13&output=embed"
        ),
        "lugares_registrados": [
            {
                "nombre": lugar.nombre,
                "consulta": consulta_ubicacion(lugar),
            }
            for lugar in lugares_registrados
        ],
    })


@login_required(login_url="login")
def contacto(request):
    form = ContactoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "¡Gracias! Recibimos tus datos de contacto.")
        return redirect("contacto")
    return render(request, "sitio/contacto.html", {"form": form})


@staff_member_required
def panel(request):
    """Muestra el administrador de Django dentro de la página (iframe)."""
    return render(request, "sitio/panel.html")
