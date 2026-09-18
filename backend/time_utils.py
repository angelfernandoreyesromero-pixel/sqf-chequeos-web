from datetime import datetime
from zoneinfo import ZoneInfo


ZONA_HORARIA_GUATEMALA = ZoneInfo('America/Guatemala')


def ahora_guatemala():
    """Devuelve la fecha y hora actual de Guatemala como datetime sin zona."""
    return datetime.now(ZONA_HORARIA_GUATEMALA).replace(tzinfo=None)