const DAY_NAMES = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado'];
const MONTH_NAMES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
const LUNCH_MINUTES = 60;

const records = [
  { seller: 'Vendedora 1', date: '2026-10-12', start: '08:02', end: '17:05', stores: 7, orders: 5, status: 'done' },
  { seller: 'Vendedora 1', date: '2026-10-13', start: '08:12', end: '16:48', stores: 6, orders: 4, status: 'done' },
  { seller: 'Vendedora 1', date: '2026-10-14', start: '08:00', end: '', currentTime: '12:30', stores: 4, orders: 3, status: 'active' },
  { seller: 'Vendedora 2', date: '2026-10-12', start: '07:55', end: '17:20', stores: 8, orders: 6, status: 'done' },
  { seller: 'Vendedora 2', date: '2026-10-13', start: '08:10', end: '17:02', stores: 7, orders: 5, status: 'done' },
  { seller: 'Vendedora 2', date: '2026-10-14', start: '08:05', end: '', currentTime: '12:30', stores: 3, orders: 2, status: 'active' },
  { seller: 'Vendedora 3', date: '2026-10-12', start: '08:05', end: '16:55', stores: 6, orders: 4, status: 'done' },
  { seller: 'Vendedora 3', date: '2026-10-13', start: '08:00', end: '17:10', stores: 7, orders: 6, status: 'done' }
];

const $ = (selector) => document.querySelector(selector);
const dateFrom = $('#dateFrom');
const dateTo = $('#dateTo');
const sellerFilter = $('#sellerFilter');
let toastTimer;

function parseTime(value) {
  if (!value) return null;
  const [hours, minutes] = value.split(':').map(Number);
  return hours * 60 + minutes;
}

function netMinutes(record) {
  const start = parseTime(record.start);
  const end = parseTime(record.end) ?? parseTime(record.currentTime);
  if (start === null || end <= start) return 0;
  return Math.max(0, end - start - LUNCH_MINUTES);
}

function formatDuration(minutes) {
  const hours = Math.floor(minutes / 60);
  const remainingMinutes = minutes % 60;
  return `${hours} h ${String(remainingMinutes).padStart(2, '0')} min`;
}

function formatDate(dateString) {
  const date = new Date(`${dateString}T12:00:00`);
  return `${DAY_NAMES[date.getDay()]} ${date.getDate()} ${MONTH_NAMES[date.getMonth()]}`;
}

function visibleRecords() {
  const from = dateFrom.value;
  const to = dateTo.value;
  const seller = sellerFilter.value;
  return records.filter((record) =>
    (!seller || seller === 'Todas' || record.seller === seller) &&
    (!from || record.date >= from) &&
    (!to || record.date <= to)
  ).sort((a, b) => a.date.localeCompare(b.date) || a.seller.localeCompare(b.seller));
}

function renderReport() {
  const rows = visibleRecords();
  const sellerCount = new Set(rows.map((row) => row.seller)).size;
  const visits = rows.reduce((total, row) => total + row.stores, 0);
  const orders = rows.reduce((total, row) => total + row.orders, 0);
  const net = rows.reduce((total, row) => total + netMinutes(row), 0);
  $('#reportSummary').innerHTML = `<span><strong>${sellerCount}</strong> ${sellerCount === 1 ? 'vendedora' : 'vendedoras'}</span><span><strong>${visits}</strong> tiendas visitadas</span><span><strong>${formatDuration(net)}</strong> horas netas</span>`;
  $('#reportRows').innerHTML = rows.map((row) => {
    const stateLabel = row.status === 'done' ? 'Finalizada' : row.status === 'active' ? 'En curso' : 'Pendiente';
    const statusClass = row.status === 'done' ? 'done' : row.status === 'active' ? 'active' : 'pending';
    const timeRange = row.end ? `${row.start} – ${row.end}` : `${row.start} – En curso`;
    const lunch = row.end || row.status === 'active' ? '1 h 00 min' : '—';
    return `<tr>
      <td class="date-cell">${escapeHtml(row.seller)}<small>${formatDate(row.date)}</small></td>
      <td>${timeRange}</td><td>${row.stores} tiendas</td><td>${row.orders}</td>
      <td>${lunch}</td><td class="hours-cell">${formatDuration(netMinutes(row))}</td>
      <td><span class="status ${statusClass}"><i class="mini-dot"></i>${stateLabel}</span></td>
    </tr>`;
  }).join('');
  $('#emptyState').hidden = rows.length > 0;
  $('#reportRows').parentElement.hidden = rows.length === 0;
}

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]);
}

function downloadReport() {
  const rows = visibleRecords();
  if (!rows.length) {
    showToast('No hay jornadas para descargar con estos filtros.');
    return;
  }
  const header = ['Vendedora', 'Fecha', 'Inicio', 'Fin', 'Tiendas visitadas', 'Ordenes', 'Almuerzo descontado', 'Horas netas', 'Estado'];
  const csvRows = rows.map((row) => [
    row.seller, row.date, row.start, row.end || 'En curso', row.stores, row.orders,
    row.end || row.status === 'active' ? '01:00' : '00:00',
    formatDuration(netMinutes(row)), row.status === 'done' ? 'Finalizada' : 'En curso'
  ]);
  const csv = [header, ...csvRows].map((line) => line.map(csvCell).join(',')).join('\r\n');
  const blob = new Blob(['\uFEFF', csv], { type: 'text/csv;charset=utf-8' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = `reporte-rutas-${sellerFilter.value.toLowerCase().replaceAll(' ', '-')}-${dateFrom.value}-a-${dateTo.value}.csv`;
  link.click();
  URL.revokeObjectURL(link.href);
  showToast('Reporte CSV descargado.');
}

function csvCell(value) {
  const text = String(value);
  return `"${text.replaceAll('"', '""')}"`;
}

function showToast(message) {
  const toast = $('#toast');
  toast.textContent = message;
  toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('show'), 2600);
}

function showToday() {
  const now = new Date();
  $('#todayLabel').textContent = `${now.getDate()} ${MONTH_NAMES[now.getMonth()]} ${now.getFullYear()}`;
}

$('#applyFilters').addEventListener('click', renderReport);
$('#downloadButton').addEventListener('click', downloadReport);
dateFrom.addEventListener('change', renderReport);
dateTo.addEventListener('change', renderReport);
sellerFilter.addEventListener('change', renderReport);

$('#assignRouteButton').addEventListener('click', () => $('#routeDialog').showModal());
$('#viewAllButton').addEventListener('click', () => activateView('equipo'));
$('#activityViewButton').addEventListener('click', () => showToast('El historial completo estará disponible en la próxima versión.'));
document.querySelectorAll('.nav-item').forEach((button) => button.addEventListener('click', () => activateView(button.dataset.view)));

function activateView(view) {
  const labels = { resumen: 'Resumen', rutas: 'Rutas y visitas', equipo: 'Equipo', reportes: 'Reportes', pedidos: 'Órdenes de compra' };
  document.querySelectorAll('.nav-item').forEach((button) => button.classList.toggle('active', button.dataset.view === view));
  $('#breadcrumbLabel').textContent = labels[view] || labels.resumen;
  $('#sidebar').classList.remove('open');
  if (view === 'reportes') {
    $('#pageTitle').textContent = 'Reportes de jornada';
    $('#pageSubtitle').textContent = 'Consulta visitas y horas netas trabajadas por día.';
    $('#reportPanel').scrollIntoView({ behavior: 'smooth', block: 'center' });
  } else if (view !== 'resumen') {
    $('#pageTitle').textContent = labels[view];
    $('#pageSubtitle').textContent = 'Esta sección estará disponible en la siguiente etapa del proyecto.';
    showToast(`${labels[view]}: sección en preparación.`);
  } else {
    $('#pageTitle').innerHTML = 'Hola, Administrador <span class="wave">✳</span>';
    $('#pageSubtitle').textContent = 'Aquí tienes el pulso de tu equipo comercial.';
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }
}

$('#mobileMenu').addEventListener('click', () => $('#sidebar').classList.toggle('open'));
$('#sidebar').addEventListener('click', (event) => {
  if (event.target === $('#sidebar')) $('#sidebar').classList.remove('open');
});

showToday();
renderReport();

if ('serviceWorker' in navigator && location.protocol.startsWith('http')) {
  window.addEventListener('load', () => navigator.serviceWorker.register('./sw.js').catch((error) => {
    console.error('No se pudo registrar el modo sin conexión:', error);
  }));
}
