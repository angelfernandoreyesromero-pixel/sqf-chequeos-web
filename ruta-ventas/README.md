# AZ Ruta

Panel prototipo para validar el seguimiento de rutas, visitas y reportes de jornada del equipo comercial AZ. Desde AZ Chequeos, abre **Ruta de Ventas** en el inicio o en la barra superior. La aplicación requiere iniciar sesión en AZ Chequeos y está disponible en `/ruta-ventas/`.

## Ejecutar localmente de forma independiente

Desde esta carpeta, inicia un servidor estático, por ejemplo:

```sh
python -m http.server 8000
```

Abre `http://localhost:8000`. El prototipo no requiere dependencias externas de JavaScript. El modo sin conexión del cascarón de la app requiere servirlo por HTTP/HTTPS; no funciona abriendo el HTML directamente desde el disco.

## Reporte de jornada

- Permite filtrar por vendedora y rango de fechas.
- Resume tiendas visitadas, órdenes y tiempo neto.
- Calcula tiempo neto como fin de jornada menos inicio menos 60 minutos de almuerzo.
- Descarga las filas filtradas como CSV.
- Las jornadas activas usan una hora de demostración como fin provisional; el reporte muestra que siguen en curso.

Los registros son datos de demostración en el código. Este prototipo no guarda ni sincroniza jornadas reales y no debe usarse para control operativo.

## Alcance y siguiente etapa

La interfaz toma como referencia la paleta azul y el logo de AZ Chequeos. Este prototipo sirve para validar diseño y flujo en navegador. Para seguimiento GPS continuo con pantalla bloqueada, captura de cámara con políticas más estrictas, operación offline con sincronización y permisos de administrador, hará falta implementar y probar la aplicación móvil y un backend autenticado. La captura de cámara desde una página web no garantiza por sí sola que el usuario no seleccione otra fuente.
