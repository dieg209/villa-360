from django.core.management.base import BaseCommand
from sitio.models import Artesania, Tradicion, ElementoCultural, Platillo, LugarTuristico


class Command(BaseCommand):
    help = "Carga datos de ejemplo (EDÍTALOS desde el admin; las coordenadas son aproximadas)."

    def handle(self, *args, **opts):
        Artesania.objects.get_or_create(
            nombre="Bordado mazahua",
            defaults=dict(descripcion="Bordado a mano en manta de algodón con técnicas como hilvanado y pepenado.",
                          tecnica="Algodón bordado, tintes naturales", comunidad="San Felipe Santiago"))
        Artesania.objects.get_or_create(
            nombre="Tejido en telar de cintura",
            defaults=dict(descripcion="Textiles tejidos en telar de cintura con técnica de doble vista.",
                          tecnica="Algodón o lana", comunidad="San Felipe Santiago"))
        Tradicion.objects.get_or_create(
            nombre="Feria del Tejido Mazahua",
            defaults=dict(descripcion="EDITA: describe fechas y actividades de la feria.", fecha="EDITA"))
        Tradicion.objects.get_or_create(
            nombre="Feria de la Barbacoa",
            defaults=dict(descripcion="EDITA: describe la feria.", fecha="EDITA"))
        ElementoCultural.objects.get_or_create(
            titulo="La lengua mazahua",
            defaults=dict(descripcion="EDITA: información sobre la lengua mazahua (jñatrjo) y su preservación."))
        ElementoCultural.objects.get_or_create(
            titulo="Gente del venado",
            defaults=dict(descripcion="El nombre “mazahua” se asocia con “gente del venado”."))
        Platillo.objects.get_or_create(
            nombre="Barbacoa", defaults=dict(descripcion="EDITA: describe la barbacoa de la región."))
        LugarTuristico.objects.get_or_create(
            nombre="Centro de Villa de Allende",
            defaults=dict(descripcion="EDITA. Coordenadas aproximadas: verifícalas en Google Maps.",
                          latitud="19.366700", longitud="-100.150000"))
        self.stdout.write(self.style.SUCCESS("Datos de ejemplo cargados."))
