from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import (
    Artesania,
    ImagenPlatillo,
    ImagenTradicion,
    LugarTuristico,
    Platillo,
    RegistroInicioSesion,
    Tradicion,
)


class AutenticacionTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="visitante",
            email="visitante@example.com",
            password="T4$K-9v!qL3pZ8",
        )

    def test_portada_muestra_el_acceso(self):
        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Inicia sesión para descubrir nuestro municipio")
        self.assertContains(response, "sitio/js/accessibility.js?v=mazahua-provisional-20261207")

    def test_crear_cuenta_carga_el_script_de_idioma_guardado(self):
        response = self.client.get(reverse("crear_cuenta"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "sitio/js/accessibility.js?v=mazahua-provisional-20261207")

    def test_secciones_requieren_iniciar_sesion(self):
        response = self.client.get(reverse("inicio"))

        self.assertRedirects(response, f"{reverse('login')}?next={reverse('inicio')}")

    def test_inicio_correcto_guarda_registro_y_abre_inicio(self):
        response = self.client.post(reverse("login"), {
            "username": "visitante",
            "email": "visitante@example.com",
            "password": "T4$K-9v!qL3pZ8",
        })

        self.assertRedirects(response, reverse("inicio"))
        self.assertEqual(RegistroInicioSesion.objects.count(), 1)
        self.assertEqual(
            RegistroInicioSesion.objects.get().usuario,
            self.user,
        )

    def test_correo_incorrecto_no_inicia_sesion_ni_se_registra(self):
        response = self.client.post(reverse("login"), {
            "username": "visitante",
            "email": "otro@example.com",
            "password": "T4$K-9v!qL3pZ8",
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.assertEqual(RegistroInicioSesion.objects.count(), 0)

    def test_crear_cuenta_guarda_usuario_con_contrasena_hasheada(self):
        response = self.client.post(reverse("crear_cuenta"), {
            "username": "nueva",
            "email": "nueva@example.com",
            "password1": "T4$K-9v!qL3pZ8",
            "password2": "T4$K-9v!qL3pZ8",
        })

        self.assertRedirects(response, reverse("login"))
        user = get_user_model().objects.get(username="nueva")
        self.assertTrue(user.check_password("T4$K-9v!qL3pZ8"))

    def test_administrador_puede_ver_registros_de_inicio(self):
        admin = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="T4$K-9v!qL3pZ8",
        )
        RegistroInicioSesion.objects.create(
            usuario=self.user,
            nombre_usuario=self.user.username,
        )
        self.client.force_login(admin)

        response = self.client.get(
            reverse("admin:sitio_registroiniciosesion_changelist")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "visitante")


class LugaresSearchTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="visitante",
            email="visitante@example.com",
            password="T4$K-9v!qL3pZ8",
        )
        self.client.force_login(user)
        LugarTuristico.objects.create(
            nombre="Laguna de la Isla",
            descripcion="Mirador rodeado de naturaleza",
            latitud="19.400000",
            longitud="-100.100000",
        )
        LugarTuristico.objects.create(
            nombre="Templo municipal",
            descripcion="Lugar histórico del centro",
            latitud="19.400000",
            longitud="-100.100000",
        )

    def test_search_only_returns_matching_registered_places(self):
        response = self.client.get(reverse("lugares"), {"q": "laguna"})

        self.assertContains(response, "Laguna de la Isla")
        self.assertNotContains(response, "Templo municipal")
        self.assertContains(response, 'class="resultado-lugar"')
        self.assertNotContains(response, "Ver galería")

    def test_search_matches_description(self):
        response = self.client.get(reverse("lugares"), {"q": "histórico"})

        self.assertContains(response, "Templo municipal")
        self.assertNotContains(response, "Laguna de la Isla")

    def test_busqueda_en_ingles_encuentra_nombre_espanol_con_acentos(self):
        LugarTuristico.objects.create(
            nombre="Plaza principal",
            descripcion="Espacio central del municipio.",
            latitud="19.373358",
            longitud="-100.148966",
        )

        response = self.client.get(reverse("lugares"), {
            "q": "Main square",
            "q_original": "Plaza principal",
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Plaza principal")
        self.assertContains(response, 'value="Main square"')
        self.assertNotContains(response, "Laguna de la Isla")

    def test_busqueda_traducida_ignora_diferencias_de_acento_y_espacios(self):
        LugarTuristico.objects.create(
            nombre="Parroquia de sanjose",
            descripcion="Templo principal de Villa de Allende.",
            latitud="19.373358",
            longitud="-100.148966",
        )

        response = self.client.get(reverse("lugares"), {
            "q": "St. Joseph Parish",
            "q_original": "Parroquia de San José",
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Parroquia de sanjose")

    def test_tarjetas_de_lugares_conservan_la_ficha_completa_para_traducir(self):
        response = self.client.get(reverse("lugares"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "data-translate-source=")


class AccesibilidadTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="visitante",
            email="visitante@example.com",
            password="T4$K-9v!qL3pZ8",
        )
        self.client.force_login(user)

    def test_menu_incluye_controles_de_accesibilidad_e_idiomas(self):
        response = self.client.get(reverse("inicio"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="siteLanguageForm"')
        self.assertContains(response, 'id="accessibilityDialog"')
        self.assertContains(response, 'id="increaseText"')
        self.assertContains(response, 'id="decreaseText"')
        self.assertContains(response, 'id="listenContent"')
        self.assertContains(response, '<option value="en">English</option>')
        self.assertContains(response, '<option value="maz">Mazahua</option>')
        self.assertContains(response, 'src="/static/sitio/js/accessibility.js')

    def test_cambiar_a_ingles_actualiza_el_idioma_del_administrador(self):
        response = self.client.post(reverse("set_language"), {
            "language": "en",
            "next": reverse("inicio"),
        })

        self.assertRedirects(response, reverse("inicio"))
        self.assertEqual(response.cookies["django_language"].value, "en")
        page = self.client.get(reverse("inicio"))
        self.assertEqual(page.wsgi_request.LANGUAGE_CODE, "en")

    def test_panel_de_administracion_conserva_el_iframe_traducible(self):
        admin = get_user_model().objects.create_superuser(
            username="administrador",
            email="admin@example.com",
            password="T4$K-9v!qL3pZ8",
        )
        self.client.force_login(admin)

        response = self.client.get(reverse("panel"))
        admin_response = self.client.get(
            reverse("admin:sitio_artesania_changelist")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="adminContentFrame"')
        self.assertEqual(admin_response.status_code, 200)
        self.assertContains(admin_response, "sitio/js/accessibility.js")


class DetalleContenidoTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="visitante",
            email="visitante@example.com",
            password="T4$K-9v!qL3pZ8",
        )
        self.client.force_login(user)

    def test_detalle_de_tradicion_muestra_su_descripcion_y_fecha(self):
        tradicion = Tradicion.objects.create(
            nombre="Fiestas y celebraciones",
            descripcion="Celebración tradicional de la comunidad.",
            fecha="Cada diciembre",
            comunidades="San Felipe Santiago\nSan Juan Buenavista",
            imagen="tradiciones/fiestas.jpg",
        )
        ImagenTradicion.objects.create(
            tradicion=tradicion,
            imagen="tradiciones/galeria/fiesta.jpg",
            pie="Danza de la comunidad",
        )

        response = self.client.get(
            reverse("tradiciones_detalle", args=[tradicion.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Celebración tradicional de la comunidad.")
        self.assertContains(response, "Cada diciembre")
        self.assertContains(response, "San Felipe Santiago")
        self.assertContains(response, "/media/tradiciones/fiestas.jpg")
        self.assertContains(response, "/media/tradiciones/galeria/fiesta.jpg")
        self.assertContains(response, "Danza de la comunidad")
        self.assertContains(response, "Volver a tradiciones")
        self.assertContains(response, "data-translate-content")

    def test_detalle_de_artesania_marca_nombre_y_ficha_para_traducir(self):
        artesania = Artesania.objects.create(
            nombre="Textiles bordados a mano",
            descripcion="Embroidery decorates blouses and tablecloths.",
            tecnica="Hand embroidery",
            comunidad="San Felipe Santiago",
        )

        response = self.client.get(
            reverse("artesania_detalle", args=[artesania.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<h1 data-translate-content>')
        self.assertContains(response, "Embroidery decorates blouses")
        self.assertContains(response, "data-translate-content")

    def test_detalle_de_gastronomia_muestra_descripcion_e_ingredientes(self):
        platillo = Platillo.objects.create(
            nombre="Tamales",
            descripcion="Platillo preparado en las fiestas.",
            ingredientes="Maíz y salsa",
            imagen="gastronomia/tamales.jpg",
        )
        ImagenPlatillo.objects.create(
            platillo=platillo,
            imagen="gastronomia/galeria/tamales-feria.jpg",
            pie="Tamales de la feria",
        )

        response = self.client.get(
            reverse("platillo_detalle", args=[platillo.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Platillo preparado en las fiestas.")
        self.assertContains(response, "Maíz y salsa")
        self.assertContains(response, "/media/gastronomia/tamales.jpg")
        self.assertContains(response, "/media/gastronomia/galeria/tamales-feria.jpg")
        self.assertContains(response, "Tamales de la feria")
        self.assertContains(response, "Volver a gastronomía")

    def test_listado_de_gastronomia_apunta_al_detalle_correcto(self):
        platillo = Platillo.objects.create(
            nombre="Tamales",
            descripcion="Platillo preparado en las fiestas.",
        )

        response = self.client.get(reverse("gastronomia"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            reverse("platillo_detalle", args=[platillo.pk]),
        )

    def test_administrador_puede_editar_comunidades_y_galerias(self):
        admin = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="T4$K-9v!qL3pZ8",
        )
        tradicion = Tradicion.objects.create(
            nombre="Fiestas y celebraciones",
            descripcion="Fiesta local",
        )
        platillo = Platillo.objects.create(
            nombre="Tamales",
            descripcion="Platillo local",
        )
        self.client.force_login(admin)

        tradicion_response = self.client.get(
            reverse("admin:sitio_tradicion_change", args=[tradicion.pk])
        )
        platillo_response = self.client.get(
            reverse("admin:sitio_platillo_change", args=[platillo.pk])
        )

        self.assertContains(tradicion_response, "Comunidades donde se celebra")
        self.assertContains(tradicion_response, "Galería de la tradición")
        self.assertContains(platillo_response, "Galería del platillo")


class MapaUbicacionesTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="visitante",
            email="visitante@example.com",
            password="T4$K-9v!qL3pZ8",
        )
        self.client.force_login(user)

    def test_listas_de_comunidades_y_bosques_estan_dentro_del_mapa(self):
        response = self.client.get(reverse("mapa"))
        categorias = response.context["ubicaciones_categorias"]

        self.assertEqual(len(categorias), 3)
        self.assertEqual(len(categorias[0]["lugares"]), 7)
        self.assertEqual(len(categorias[1]["lugares"]), 7)
        self.assertEqual(len(categorias[2]["lugares"]), 2)
        self.assertContains(response, "San Felipe Santiago")
        self.assertContains(response, "Vare Chiquichuca")
        self.assertContains(response, "Parque Nacional Bosencheve")
        self.assertContains(response, "Parque Ecoturístico Salitre del Cerro")
        self.assertContains(response, "Deportivo San José Villa de Allende")
        self.assertContains(response, 'id="mapaLugares"')

    def test_lugares_usuales_abren_coordenadas_o_busqueda_por_nombre(self):
        LugarTuristico.objects.create(
            nombre="Plaza con coordenadas",
            descripcion="Lugar con ubicación precisa.",
            latitud="19.366700",
            longitud="-100.150000",
        )
        LugarTuristico.objects.create(
            nombre="Parroquia de San José",
            descripcion="Lugar sin coordenadas cargadas.",
            latitud="0.000001",
            longitud="-0.000001",
        )

        response = self.client.get(reverse("lugares"))
        tarjetas = {
            item["lugar"].nombre: item
            for item in response.context["tarjetas_lugares"]
        }

        self.assertEqual(
            tarjetas["Plaza con coordenadas"]["url"],
            f'{reverse("mapa")}?ubicacion=19.3667%2C-100.15',
        )
        self.assertIn(
            "Parroquia+de+San+Jos%C3%A9",
            tarjetas["Parroquia de San José"]["url"],
        )
        self.assertTrue(tarjetas["Parroquia de San José"]["url"].startswith(reverse("mapa")))
        self.assertEqual(
            tarjetas["Parroquia de San José"]["boton"],
            "Ver ubicación",
        )

    def test_tarjetas_de_comunidades_y_bosques_abren_sus_listas(self):
        LugarTuristico.objects.create(
            nombre="Comunidades Mazahuas",
            descripcion="Comunidades del municipio.",
            latitud="0.000001",
            longitud="-0.000001",
        )
        LugarTuristico.objects.create(
            nombre="Bosques y areas naturales",
            descripcion="Áreas naturales del municipio.",
            latitud="0.000001",
            longitud="-0.000001",
        )

        response = self.client.get(reverse("lugares"))
        tarjetas = {
            item["lugar"].nombre: item
            for item in response.context["tarjetas_lugares"]
        }

        self.assertEqual(
            tarjetas["Comunidades Mazahuas"]["url"],
            f'{reverse("mapa")}?categoria=comunidades',
        )
        self.assertEqual(
            tarjetas["Bosques y areas naturales"]["url"],
            f'{reverse("mapa")}?categoria=bosques',
        )

    def test_mapa_muestra_ambas_listas_y_ver_mas_lugares(self):
        response = self.client.get(reverse("mapa"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "San Felipe Santiago")
        self.assertContains(response, "Parque Nacional Bosencheve")
        self.assertContains(response, "Ver más lugares")
        self.assertContains(response, 'id="verMasLugares"')
        self.assertContains(response, "data-mapa-consulta=")
        self.assertEqual(len(response.context["ubicaciones_categorias"]), 3)

    def test_ver_mas_lugares_lista_registros_en_el_mismo_mapa(self):
        LugarTuristico.objects.create(
            nombre="Plaza principal",
            descripcion="Punto central del municipio.",
            latitud="19.366700",
            longitud="-100.150000",
        )

        response = self.client.get(reverse("mapa"))

        self.assertContains(response, "Plaza principal")
        self.assertContains(response, "id=\"lugaresRegistrados\"")
        self.assertContains(
            response,
            'data-mapa-consulta="19.3733575,-100.1489655"',
        )

    def test_plaza_principal_toros_y_unidad_deportiva_usan_su_ubicacion(self):
        for nombre in ("Plaza principal", "Plaza de toros", "Unidad deportiva"):
            LugarTuristico.objects.create(
                nombre=nombre,
                descripcion="Ubicación de prueba.",
                latitud="0.000001",
                longitud="-0.000001",
            )

        response = self.client.get(reverse("lugares"))
        tarjetas = {
            item["lugar"].nombre: item
            for item in response.context["tarjetas_lugares"]
        }

        self.assertIn(
            "19.3733575%2C-100.1489655",
            tarjetas["Plaza principal"]["url"],
        )
        self.assertIn(
            "Acercamiento+Nacional+253",
            tarjetas["Plaza de toros"]["url"],
        )
        self.assertIn(
            "19.3725595%2C-100.1462275",
            tarjetas["Unidad deportiva"]["url"],
        )

    def test_seleccion_desde_tarjeta_abre_el_mapa_en_su_misma_pagina(self):
        response = self.client.get(
            reverse("mapa"),
            {"ubicacion": "Plaza de Toros, Acercamiento Nacional 253"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "https://www.google.com/maps?q=Plaza+de+Toros%2C+Acercamiento+Nacional+253",
        )
