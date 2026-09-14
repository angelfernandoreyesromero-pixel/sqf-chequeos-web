// Utilidades generales para la aplicación

// Mostrar alerta
function mostrarAlerta(tipo, mensaje) {
    const alertDiv = document.getElementById('alert');
    if (!alertDiv) return;
    
    alertDiv.className = `alert alert-${tipo} show`;
    alertDiv.textContent = mensaje;
    alertDiv.style.display = 'block';
    
    // Desaparecer después de 5 segundos
    setTimeout(() => {
        alertDiv.style.display = 'none';
    }, 5000);
}

// Validar formulario
function validarFormulario(formId) {
    const form = document.getElementById(formId);
    if (!form.checkValidity()) {
        form.reportValidity();
        return false;
    }
    return true;
}

// Formatear fecha
function formatearFecha(fecha) {
    const d = new Date(fecha);
    const dia = String(d.getDate()).padStart(2, '0');
    const mes = String(d.getMonth() + 1).padStart(2, '0');
    const año = d.getFullYear();
    return `${dia}/${mes}/${año}`;
}

// Obtener fecha actual en formato local
function obtenerFechaActual() {
    const ahora = new Date();
    return formatearFecha(ahora);
}

// Obtener hora actual
function obtenerHoraActual() {
    const ahora = new Date();
    const horas = String(ahora.getHours()).padStart(2, '0');
    const minutos = String(ahora.getMinutes()).padStart(2, '0');
    return `${horas}:${minutos}`;
}

// Obtener día de la semana
function obtenerDiaActual() {
    const dias = ['Domingo', 'Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado'];
    return dias[new Date().getDay()];
}

// Enviar formulario vía AJAX
async function enviarFormulario(formId, endpoint) {
    if (!validarFormulario(formId)) return;
    
    const form = document.getElementById(formId);
    const formData = new FormData(form);
    
    try {
        const response = await fetch(endpoint, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            mostrarAlerta('success', data.mensaje || 'Formulario guardado correctamente');
            // Redirigir o limpiar formulario
            setTimeout(() => {
                window.location.href = data.redirect || '/';
            }, 2000);
        } else {
            mostrarAlerta('danger', data.error || 'Error al guardar el formulario');
        }
    } catch (error) {
        mostrarAlerta('danger', 'Error: ' + error.message);
    }
}
