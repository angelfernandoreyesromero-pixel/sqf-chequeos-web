// Canvas para captura de firmas digitales

class CanvasFirma {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.isDrawing = false;
        this.lastX = 0;
        this.lastY = 0;
        this.tieneTrazo = false;
        
        this.setupCanvas();
        this.attachEvents();
    }
    
    setupCanvas() {
        // Configurar tamaño del canvas
        const rect = this.canvas.getBoundingClientRect();
        this.canvas.width = rect.width;
        this.canvas.height = rect.height;
        
        // Llenar de blanco
        this.ctx.fillStyle = 'white';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);

        const firmaInicial = this.canvas.dataset.firmaInicial;
        if (firmaInicial && firmaInicial.startsWith('data:image/')) {
            const imagen = new Image();
            imagen.onload = () => {
                this.ctx.drawImage(imagen, 0, 0, this.canvas.width, this.canvas.height);
                this.tieneTrazo = true;
            };
            imagen.src = firmaInicial;
        }
    }
    
    attachEvents() {
        this.canvas.addEventListener('mousedown', (e) => this.startDrawing(e));
        this.canvas.addEventListener('mousemove', (e) => this.draw(e));
        this.canvas.addEventListener('mouseup', () => this.stopDrawing());
        this.canvas.addEventListener('mouseout', () => this.stopDrawing());
        
        // Eventos táctiles para móviles
            this.canvas.addEventListener('touchstart', (e) => {
                e.preventDefault();
                this.startDrawing(e);
            }, { passive: false });
            this.canvas.addEventListener('touchmove', (e) => {
                e.preventDefault();
                this.draw(e);
            }, { passive: false });
        this.canvas.addEventListener('touchend', () => this.stopDrawing());
            this.canvas.addEventListener('touchcancel', () => this.stopDrawing());
    }
    
    startDrawing(e) {
        this.isDrawing = true;
        const rect = this.canvas.getBoundingClientRect();
        const point = this.getEventPoint(e);
        this.lastX = point.x - rect.left;
        this.lastY = point.y - rect.top;
    }
    
    draw(e) {
        if (!this.isDrawing) return;
        
        const rect = this.canvas.getBoundingClientRect();
        const point = this.getEventPoint(e);
        const x = point.x - rect.left;
        const y = point.y - rect.top;
        
        this.ctx.strokeStyle = 'black';
        this.ctx.lineWidth = 2;
        this.ctx.lineCap = 'round';
        this.ctx.lineJoin = 'round';
        
        this.ctx.beginPath();
        this.ctx.moveTo(this.lastX, this.lastY);
        this.ctx.lineTo(x, y);
        this.ctx.stroke();
        
        this.lastX = x;
        this.lastY = y;
        this.tieneTrazo = true;
    }
    
    stopDrawing() {
        this.isDrawing = false;
    }
    
    getEventPoint(e) {
        if (e.touches) {
            return { x: e.touches[0].clientX, y: e.touches[0].clientY };
        }
        return { x: e.clientX, y: e.clientY };
    }
    
    limpiar() {
        this.ctx.fillStyle = 'white';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
        this.tieneTrazo = false;
    }
    
    obtenerImagen() {
        if (!this.tieneTrazo) return null;
        return this.canvas.toDataURL('image/png');
    }
}

function limpiarFirma(canvasId) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const contexto = canvas.getContext('2d');
    contexto.fillStyle = 'white';
    contexto.fillRect(0, 0, canvas.width, canvas.height);
}

function agregarFirmasAlFormulario(formData, permitirIncompletas = false) {
    const firmasFaltantes = [];
    document.querySelectorAll('canvas[data-firma]').forEach((canvas) => {
        const firma = canvas.toDataURL('image/png');
        const contexto = canvas.getContext('2d');
        const pixeles = contexto.getImageData(0, 0, canvas.width, canvas.height).data;
        let tieneTrazo = false;
        for (let indice = 0; indice < pixeles.length; indice += 4) {
            if (pixeles[indice] < 245 || pixeles[indice + 1] < 245 || pixeles[indice + 2] < 245) {
                tieneTrazo = true;
                break;
            }
        }
        if (tieneTrazo) {
            const nombre = canvas.dataset.formField || (canvas.id === 'canvasFirmaVer'
                ? 'firma_verificacion'
                : canvas.id === 'canvasFirmaSup'
                    ? 'firma_supervisor'
                    : 'firma_responsable');
            formData.append(nombre, firma);
        } else {
            firmasFaltantes.push(canvas.id);
        }
    });
    if (firmasFaltantes.length && !permitirIncompletas) {
        throw new Error('Debes completar todas las firmas antes de guardar.');
    }
}

// Inicializar canvas cuando el documento esté listo
document.addEventListener('DOMContentLoaded', () => {
    const lienzos = document.querySelectorAll('canvas[data-firma]');
    lienzos.forEach(canvas => {
        new CanvasFirma(canvas.id);
    });
});
