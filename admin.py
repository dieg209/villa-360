from django.contrib import admin
from .models import (Artesania, ImagenArtesania, Tradicion, ImagenTradicion,
                     ElementoCultural, Platillo, ImagenPlatillo, LugarTuristico,
                     ImagenLugar, Contacto, RegistroInicioSesion)

admin.site.site_header = "Administración · Villa de Allende"
admin.site.site_title = "Villa de Allende"
admin.site.index_title = "Panel de contenido"


class ImagenArtesaniaInline(admin.TabularInline):
    model = ImagenArtesania
    extra = 1


class ImagenLugarInline(admin.TabularInline):
    model = ImagenLugar
    extra = 1


class ImagenTradicionInline(admin.TabularInline):
    model = ImagenTradicion
    extra = 1


class ImagenPlatilloInline(admin.TabularInline):
    model = ImagenPlatillo
    extra = 1


class SiteContentAdmin(admin.ModelAdmin):
    class Media:
        js = ("sitio/js/accessibility.js",)


@admin.register(Artesania)
class ArtesaniaAdmin(SiteContentAdmin):
    list_display = ("nombre", "comunidad", "orden")
    search_fields = ("nombre", "comunidad")
    inlines = [ImagenArtesaniaInline]


@admin.register(LugarTuristico)
class LugarAdmin(SiteContentAdmin):
    list_display = ("nombre", "latitud", "longitud", "orden")
    search_fields = ("nombre",)
    inlines = [ImagenLugarInline]


@admin.register(Tradicion)
class TradicionAdmin(SiteContentAdmin):
    list_display = ("nombre", "fecha", "comunidades", "orden")
    search_fields = ("nombre", "comunidades")
    inlines = [ImagenTradicionInline]


@admin.register(ElementoCultural)
class ElementoAdmin(SiteContentAdmin):
    list_display = ("titulo", "orden")


@admin.register(Platillo)
class PlatilloAdmin(SiteContentAdmin):
    list_display = ("nombre", "orden")
    inlines = [ImagenPlatilloInline]


@admin.register(Contacto)
class ContactoAdmin(SiteContentAdmin):
    list_display = ("nombre", "correo", "telefono", "fecha")
    search_fields = ("nombre", "correo")
    list_filter = ("fecha",)


@admin.register(RegistroInicioSesion)
class RegistroInicioSesionAdmin(SiteContentAdmin):
    list_display = ("nombre_usuario", "usuario", "fecha")
    search_fields = ("nombre_usuario", "usuario__email")
    list_filter = ("fecha",)
    readonly_fields = ("usuario", "nombre_usuario", "fecha")

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser or request.user.has_perm(
            "sitio.view_registroiniciosesion"
        )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
