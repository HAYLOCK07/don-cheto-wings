const $ = id => document.getElementById(id);
const esc = x => String(x ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const money = n => new Intl.NumberFormat('es-MX', { style: 'currency', currency: 'MXN' }).format(Number(n || 0));
const date = x => {
    if (!x) return '—';
    const raw = String(x).trim();

    // Fecha sin hora: se muestra sin convertir zona horaria
    const soloFecha = raw.match(/^(\d{4})-(\d{2})-(\d{2})$/);
    if (soloFecha) {
        const [, anio, mes, dia] = soloFecha;
        return `${Number(dia)}/${Number(mes)}/${anio}`;
    }

    // Si no trae zona horaria, se asume que está en UTC
    const tieneZona = /(GMT|Z|[+-]\d{2}:?\d{2})$/i.test(raw);
    const d = new Date(tieneZona ? raw : raw.replace(' ', 'T') + 'Z');

    return isNaN(d) ? raw : d.toLocaleString('es-MX');
};
const roleNames = { ADMIN: 'Administrador', EMPLEADO: 'Cajero / Mostrador', CAJERO: 'Cajero', COCINERO: 'Cocinero' };

let me, products = [], customers = [], orders = [], users = [], insumos = [], recetas = [], movimientos = [], bitacora = [], promociones = [], cart = [], page = 'inicio';
let activeCharts = [];
let selectedCategory = null;
let chatHistory = [
    { role: 'bot', text: '¡Hola! Soy el Asistente Estratégico de IA de Don Cheto Wings. Pregúntame sobre ventas, inventario crítico, proyecciones de Monte Carlo, correlaciones o riesgos operativos.' }
];

async function api(url, options = {}) {
    const r = await fetch('/api' + url, { headers: { 'Content-Type': 'application/json' }, ...options });
    let data;
    try { data = await r.json(); } catch { data = {}; }
    if (r.status === 401) { location.href = '/'; throw Error('Sesión expirada'); }
    if (!r.ok) throw Error(data.error || 'Error en la solicitud');
    return data;
}

function toast(s) {
    $('toast').textContent = s;
    $('toast').classList.add('show');
    setTimeout(() => $('toast').classList.remove('show'), 3500);
}

function formData(form) {
    return Object.fromEntries(new FormData(form));
}

function destroyCharts() {
    activeCharts.forEach(c => { try { c.destroy(); } catch {} });
    activeCharts = [];
}

const menus = {
    ADMIN: [
        ['inicio', 'Resumen Operativo'],
        ['dashboard', 'Dashboard SAD'],
        ['metodos_sad', 'Métodos SAD'],
        ['chatbot', 'Asistente IA'],
        ['productos', 'Productos'],
        ['insumos', 'Insumos y Recetas'],
        ['usuarios', 'Empleados'],
        ['clientes', 'Clientes'],
        ['ventas', 'Ventas'],
        ['caja', 'Caja'],
        ['reportes', 'Reportes PDF'],
        ['auditoria', 'Kardex y Auditoría']
    ],
    EMPLEADO: [
        ['nueva', 'Nueva venta'],
        ['cocina', 'Cocina'],
        ['ventas', 'Ventas y Cobros'],
        ['clientes', 'Clientes'],
        ['caja', 'Mi caja']
    ],
    CAJERO: [
        ['nueva', 'Nueva venta'],
        ['cocina', 'Cocina'],
        ['ventas', 'Ventas y Cobros'],
        ['clientes', 'Clientes'],
        ['caja', 'Mi caja']
    ],
    COCINERO: [
        ['cocina', 'Pedidos en cocina']
    ]
};

async function refresh() {
    const tasks = [
        api('/productos').then(x => products = x),
        api('/pedidos').then(x => orders = x)
    ];
    if (me.rol === 'ADMIN') {
        tasks.push(api('/usuarios').then(x => users = x));
        tasks.push(api('/insumos').then(x => insumos = x).catch(() => insumos = []));
        tasks.push(api('/recetas').then(x => recetas = x).catch(() => recetas = []));
        tasks.push(api('/movimientos-inventario').then(x => movimientos = x).catch(() => movimientos = []));
        tasks.push(api('/bitacora').then(x => bitacora = x).catch(() => bitacora = []));
    }
    if (me.rol !== 'COCINERO') {
        tasks.push(api('/clientes').then(x => customers = x));
        tasks.push(api('/promociones').then(x => promociones = x).catch(() => promociones = []));
    }
    await Promise.all(tasks);
}

function table(head, rows) {
    return `<div class="table-wrap"><table><thead><tr>${head.map(h => `<th>${esc(h)}</th>`).join('')}</tr></thead><tbody>${rows.join('') || `<tr><td colspan="${head.length}" class="empty">Sin registros</td></tr>`}</tbody></table></div>`;
}

function stateTag(p) {
    return `<span class="tag ${p.estado === 'LISTO' || p.estado === 'ENTREGADO' ? 'green' : p.estado === 'PREPARANDO' ? 'orange' : ''}">${esc(p.estado)}</span>`;
}

function section(title, body, extra = '') {
    return `<section class="section"><div class="section-head"><h2>${title}</h2>${extra}</div>${body}</section>`;
}

const subtitles = {
    inicio: 'Vista general del turno, ventas del día y actividad reciente',
    dashboard: 'Indicadores ejecutivos, 6 gráficas interactivas y control de insumos',
    metodos_sad: 'Simulación de Monte Carlo, correlación de Pearson y matriz de riesgos',
    chatbot: 'Consulta estratégica asistida con datos reales y análisis SAD',
    productos: 'Catálogo de platillos, precios, existencias y estado operativo',
    insumos: 'Control de materia prima, recetas por platillo y descuento automático al vender',
    usuarios: 'Gestión de cuentas del personal y asignación de roles',
    clientes: 'Directorio de clientes y registro de contacto',
    ventas: 'Historial de pedidos, estados de cocina, cobros e impresión de tickets',
    caja: 'Corte y resumen de ingresos del día por método de pago',
    reportes: 'Reportes administrativos exportables en PDF: ventas e inventario',
    cocina: 'Seguimiento de comandas activas y tiempos de preparación'
};

function setNav() {
    const list = menus[me.rol] || menus.EMPLEADO;
    $('nav').innerHTML = list.map(([key, name]) => `<button class="nav-btn ${page === key ? 'active' : ''}" data-page="${key}">${name}</button>`).join('');
    $('identity').innerHTML = `<strong>${esc(me.nombre)}</strong><small>${esc(roleNames[me.rol] || me.rol)}</small>`;
    $('roleBadge').textContent = roleNames[me.rol] || me.rol;
    $('title').textContent = list.find(x => x[0] === page)?.[1] || 'Panel';
    if ($('subtitle')) $('subtitle').textContent = subtitles[page] || '';
}

async function render() {
    destroyCharts();
    setNav();
    let html = '';
    if (page === 'inicio') html = await home();
    if (page === 'dashboard') { await recargarDashboard(); return; }
    if (page === 'metodos_sad') { html = sadMethodsPage(); $('view').innerHTML = html; return; }
    if (page === 'chatbot') { html = chatbotPage(); $('view').innerHTML = html; scrollChatBottom(); return; }
    if (page === 'productos') html = productsPage();
    if (page === 'insumos') { renderInsumosPage(); return; }
    if (page === 'auditoria') html = auditPage();
    if (page === 'usuarios') html = usersPage();
    if (page === 'clientes') html = clientsPage();
    if (page === 'nueva') html = newOrderPage();
    if (page === 'ventas') html = ordersPage();
    if (page === 'caja') html = await cashPage();
    if (page === 'reportes') html = reportsPage();
    if (page === 'cocina') html = kitchenPage();
    $('view').innerHTML = html;
}

function renderInsumosPage() {
    const criticos = insumos.filter(i => Number(i.existencia_actual) <= Number(i.stock_minimo)).length;
    const prodOpts = products.filter(p => p.activo).map(p => `<option value="${p.id}">${esc(p.nombre)}</option>`).join('');
    const insOpts = insumos.map(i => `<option value="${i.id}">${esc(i.nombre)} (${esc(i.unidad_medida)})</option>`).join('');

    $('view').innerHTML = `
        <div class="grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin-bottom:18px;">
            <div class="card"><small class="muted">Total de insumos</small><h2 style="margin:6px 0 0;">${insumos.length}</h2></div>
            <div class="card"><small class="muted">En alerta / Reabastecer</small><h2 style="margin:6px 0 0;color:${criticos > 0 ? '#f87171' : '#34d399'};">${criticos}</h2></div>
            <div class="card"><small class="muted">Recetas vinculadas</small><h2 style="margin:6px 0 0;">${recetas.length}</h2></div>
        </div>

        <div class="card" style="margin-bottom:18px;">
            <h3 style="margin-top:0;">Registrar nuevo insumo</h3>
            <form id="newInsumoForm" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;align-items:end;">
                <div><label style="display:block;font-size:.82rem;margin-bottom:4px;">Insumo</label><input name="nombre" required placeholder="Ej. Alitas frescas"></div>
                <div><label style="display:block;font-size:.82rem;margin-bottom:4px;">Proveedor</label><input name="proveedor" value="Proveedor Local"></div>
                <div><label style="display:block;font-size:.82rem;margin-bottom:4px;">Unidad</label>
                    <select name="unidad_medida">
                        <option value="KG">Kilogramos (KG)</option>
                        <option value="LITROS">Litros (LITROS)</option>
                        <option value="PIEZAS">Piezas (PIEZAS)</option>
                        <option value="GRAMOS">Gramos (GRAMOS)</option>
                        <option value="ML">Mililitros (ML)</option>
                    </select>
                </div>
                <div><label style="display:block;font-size:.82rem;margin-bottom:4px;">Existencia inicial</label><input name="existencia_actual" type="number" step="0.01" min="0" required placeholder="0"></div>
                <div><label style="display:block;font-size:.82rem;margin-bottom:4px;">Stock mínimo</label><input name="stock_minimo" type="number" step="0.01" min="0" required placeholder="5"></div>
                <div><label style="display:block;font-size:.82rem;margin-bottom:4px;">Costo unitario ($)</label><input name="costo_unitario" type="number" step="0.01" min="0" required placeholder="0.00"></div>
                <button type="submit" class="btn primary">Guardar insumo</button>
            </form>
        </div>

        <div class="card" style="margin-bottom:18px;">
            <h3 style="margin-top:0;">Inventario y abastecimiento</h3>
            <div style="overflow-x:auto;">
                <table class="table" style="width:100%;border-collapse:collapse;">
                    <thead><tr><th>Insumo</th><th>Proveedor</th><th>Existencia</th><th>Stock mínimo</th><th>Costo unit.</th><th>Estado</th><th>Entrada de proveedor</th><th>Acción</th></tr></thead>
                    <tbody>
                        ${insumos.map(i => {
                            const bajo = Number(i.existencia_actual) <= Number(i.stock_minimo);
                            return `<tr>
                                <td><strong>${esc(i.nombre)}</strong></td>
                                <td>${esc(i.proveedor || 'Proveedor General')}</td>
                                <td>${Number(i.existencia_actual).toFixed(2)} ${esc(i.unidad_medida)}</td>
                                <td>${Number(i.stock_minimo).toFixed(2)} ${esc(i.unidad_medida)}</td>
                                <td>${money(i.costo_unitario)}</td>
                                <td><span class="pill" style="background:${bajo ? 'rgba(239,68,68,.18)' : 'rgba(16,185,129,.18)'};color:${bajo ? '#f87171' : '#34d399'};">${bajo ? 'REABASTECER' : 'ÓPTIMO'}</span></td>
                                <td><div style="display:flex;gap:6px;align-items:center;"><input id="qty_insumo_${i.id}" type="number" step="0.5" min="0.5" placeholder="+ Cant." style="width:85px;padding:6px 8px;"><button type="button" class="btn primary" data-supply="${i.id}">+ Surtir</button></div></td>
                                <td><button type="button" class="btn small danger" data-del-insumo="${i.id}">Eliminar</button></td>
                            </tr>`;
                        }).join('')}
                    </tbody>
                </table>
            </div>
        </div>

        <div class="card">
            <h3 style="margin-top:0;">Recetas por platillo (Descuento automático en POS)</h3>
            <form id="recetaForm" class="form-grid" style="margin-bottom:14px;">
                <label>Producto del menú<select name="producto_id" required>${prodOpts}</select></label>
                <label>Insumo requerido<select name="insumo_id" required>${insOpts}</select></label>
                <label>Cantidad por unidad vendida<input name="cantidad_requerida" type="number" step="0.001" min="0.001" placeholder="Ej. 0.450" required></label>
                <button type="submit" class="btn primary">Vincular a receta</button>
            </form>
            ${table(['Platillo', 'Insumo descontado', 'Consumo por orden', 'Acción'], recetas.map(r => `<tr><td>${esc(r.producto)}</td><td>${esc(r.insumo)}</td><td>${Number(r.cantidad_requerida).toFixed(3)} ${esc(r.unidad_medida)}</td><td><button type="button" class="btn small danger" data-del-receta="${r.id}">Quitar</button></td></tr>`))}
        </div>
    `;

    $('newInsumoForm').onsubmit = async e => {
        e.preventDefault();
        try {
            await api('/insumos', { method: 'POST', body: JSON.stringify(formData(e.target)) });
            toast('Insumo registrado');
            await refresh();
            await render();
        } catch (err) { toast(err.message); }
    };

    $('recetaForm').onsubmit = async e => {
        e.preventDefault();
        try {
            await api('/recetas', { method: 'POST', body: JSON.stringify(formData(e.target)) });
            toast('Insumo vinculado a la receta del platillo');
            await refresh();
            await render();
        } catch (err) { toast(err.message); }
    };

    document.querySelectorAll('[data-supply]').forEach(btn => {
        btn.onclick = async () => {
            try {
                const id = btn.dataset.supply;
                const cant = Number($('qty_insumo_' + id).value);
                if (!cant || cant <= 0) throw Error('Ingresa una cantidad válida a surtir');
                await api('/insumos/' + id + '/abastecer', { method: 'POST', body: JSON.stringify({ cantidad: cant }) });
                toast('Abastecimiento registrado (+' + cant + ')');
                await refresh();
                await render();
            } catch (err) { toast(err.message); }
        };
    });
}

function auditPage() {
    return section('Kardex de Movimientos de Inventario (Entradas y Salidas por Venta)', table(
        ['Fecha', 'Insumo', 'Tipo', 'Cantidad', 'Usuario', 'Observación'],
        movimientos.map(m => `<tr>
            <td>${date(m.creado_en)}</td>
            <td><strong>${esc(m.insumo)}</strong></td>
            <td><span class="tag ${m.tipo === 'ENTRADA_COMPRA' ? 'green' : 'orange'}">${esc(m.tipo)}</span></td>
            <td>${Number(m.cantidad).toFixed(3)} ${esc(m.unidad_medida)}</td>
            <td>${esc(m.usuario)}</td>
            <td>${esc(m.observacion || '—')}</td>
        </tr>`)
    )) + section('Bitácora de Auditoría del Sistema', table(
        ['Fecha', 'Usuario', 'Módulo', 'Acción registrada'],
        bitacora.map(b => `<tr><td>${date(b.creado_en)}</td><td>${esc(b.usuario)}</td><td><strong>${esc(b.modulo)}</strong></td><td>${esc(b.accion)}</td></tr>`)
    ));
}

async function home() {
    if (me.rol === 'COCINERO') return kitchenPage();
    const s = await api('/resumen');
    return `<div class="cards">
        <div class="card"><span class="muted">Ventas cobradas hoy</span><div class="number">${s.ventas}</div></div>
        <div class="card"><span class="muted">Ingresos del día</span><div class="number">${money(s.total)}</div></div>
        <div class="card"><span class="muted">Pedidos visibles</span><div class="number">${orders.length}</div></div>
        <div class="card"><span class="muted">Productos activos</span><div class="number">${products.filter(p => p.activo).length}</div></div>
    </div>${section('Últimos pedidos', ordersTable(orders.slice(0, 8)))}`;
}

// ==========================================
// MÓDULO 1: DASHBOARD EJECUTIVO SAD (6 GRÁFICAS + INTERACTIVIDAD)
// ==========================================
let dashCache = null;
async function dashboardPage() {
    const query = selectedCategory ? '?categoria=' + encodeURIComponent(selectedCategory) : '';
    dashCache = await api('/dashboard' + query);
    const k = dashCache.kpis;
    const bannerFiltro = selectedCategory
        ? `<div class="card" style="margin-bottom:16px;display:flex;justify-content:space-between;align-items:center;border:1px solid #ff941b;">
            <span>Filtro interactivo activo por categoría: <strong style="color:#ff941b;">${esc(selectedCategory)}</strong></span>
            <button type="button" class="btn small primary" id="clearDashFilter">Mostrar todas las categorías</button>
           </div>`
        : `<p class="hint" style="margin-bottom:14px;">Tip interactivo: Haz clic sobre cualquier barra en <strong>"Ventas por categoría"</strong> para filtrar dinámicamente los KPIs y las gráficas del tablero.</p>`;

    return `
    ${bannerFiltro}
    <div class="cards">
        <div class="card"><span class="muted">Pedidos cobrados ${selectedCategory ? '(' + esc(selectedCategory) + ')' : 'históricos'}</span><div class="number">${k.total_pedidos}</div></div>
        <div class="card"><span class="muted">Ingresos acumulados</span><div class="number">${money(k.ingresos_totales)}</div></div>
        <div class="card"><span class="muted">Ticket promedio</span><div class="number">${money(k.ticket_promedio)}</div></div>
        <div class="card"><span class="muted">Insumos monitoreados</span><div class="number">${dashCache.insumos.length}</div></div>
    </div>
    <div class="two-col">
        ${section('1. Ventas por categoría (Clic en barra para filtrar)', '<canvas id="chartCategorias" height="200" style="cursor:pointer;"></canvas>')}
        ${section('2. Tendencia de ventas (Últimos 14 días)', '<canvas id="chartVentasDia" height="200"></canvas>')}
    </div>
    <div class="two-col">
        ${section('3. Top productos más vendidos', '<canvas id="chartTopProd" height="200"></canvas>')}
        ${section('4. Afluencia de ventas por hora del día', '<canvas id="chartHoras" height="200"></canvas>')}
    </div>
    <div class="two-col">
        ${section('5. Distribución por método de pago', '<canvas id="chartMetodosPago" height="200"></canvas>')}
        ${section('6. Nivel actual de insumos vs stock mínimo', '<canvas id="chartInsumos" height="200"></canvas>')}
    </div>`;
}
let dashReq = 0;
async function recargarDashboard() {
    const miReq = ++dashReq;
    destroyCharts();
    $('view').innerHTML = '<p class="muted" style="padding:24px">Cargando dashboard…</p>';
    try {
        const html = await dashboardPage();
        if (miReq !== dashReq || page !== 'dashboard') return;
        destroyCharts();
        $('view').innerHTML = html;
        initDashboardCharts();
    } catch (err) {
        if (miReq !== dashReq) return;
        $('view').innerHTML = '<p class="danger" style="padding:24px">No se pudo cargar el dashboard: ' + esc(err.message) + '</p>';
        toast(err.message);
    }
}
function initDashboardCharts() {
    if (!dashCache || typeof Chart === 'undefined') return;

    // 1. Gráfica Interactiva Maestra: Ventas por categoría
    const cats = dashCache.ventas_categoria.length ? dashCache.ventas_categoria : [{ categoria: 'Sin datos', ingresos: 0 }];
    activeCharts.push(new Chart($('chartCategorias'), {
        type: 'bar',
        data: {
            labels: cats.map(c => c.categoria),
            datasets: [{
                label: 'Ingresos por categoría ($)',
                data: cats.map(c => Number(c.ingresos)),
                backgroundColor: cats.map(c => c.categoria === selectedCategory ? '#38bdf8' : '#ff941b'),
                borderRadius: 6
            }]
        },
        options: {
            onClick: async (_, elements) => {
                if (!elements.length) return;
                const idx = elements[0].index;
                const clickedCat = cats[idx].categoria;
                if (clickedCat === 'Sin datos') return;
                selectedCategory = (selectedCategory === clickedCat) ? null : clickedCat;
setTimeout(recargarDashboard, 0);
            }
        }
    }));

    // 2. Últimos 14 días
    const ventas = dashCache.ventas_dia.length ? dashCache.ventas_dia : [{ fecha: 'Hoy', total: Number(dashCache.kpis.ingresos_totales || 0) }];
    activeCharts.push(new Chart($('chartVentasDia'), {
        type: 'line',
        data: {
            labels: ventas.map(v => String(v.fecha).slice(0, 10)),
            datasets: [{ label: 'Ventas ($)', data: ventas.map(v => Number(v.total)), borderColor: '#ff941b', backgroundColor: 'rgba(255,148,27,0.2)', fill: true, tension: 0.3 }]
        }
    }));

    // 3. Top productos
    const top = dashCache.top_productos.length ? dashCache.top_productos : [{ nombre: 'Sin ventas aún', cantidad: 0 }];
    activeCharts.push(new Chart($('chartTopProd'), {
        type: 'bar',
        data: {
            labels: top.map(p => p.nombre),
            datasets: [{ label: 'Unidades vendidas', data: top.map(p => Number(p.cantidad)), backgroundColor: '#10b981' }]
        }
    }));

    // 4. Ventas por hora del día
    const horas = dashCache.ventas_hora.length ? dashCache.ventas_hora : [{ hora: 14, ingresos: 0 }];
    activeCharts.push(new Chart($('chartHoras'), {
        type: 'bar',
        data: {
            labels: horas.map(h => String(h.hora).padStart(2, '0') + ':00'),
            datasets: [{ label: 'Ingresos por hora ($)', data: horas.map(h => Number(h.ingresos)), backgroundColor: '#6366f1' }]
        }
    }));

    // 5. Métodos de pago
    const pagos = dashCache.metodos_pago.length ? dashCache.metodos_pago : [{ metodo_pago: 'Sin cobros', total: 1 }];
    activeCharts.push(new Chart($('chartMetodosPago'), {
        type: 'doughnut',
        data: {
            labels: pagos.map(m => m.metodo_pago),
            datasets: [{ data: pagos.map(m => Number(m.total)), backgroundColor: ['#ff941b', '#2e7d32', '#1565c0', '#6a1b9a'] }]
        }
    }));

    // 6. Insumos vs stock mínimo
    const ins = dashCache.insumos;
    activeCharts.push(new Chart($('chartInsumos'), {
        type: 'bar',
        data: {
            labels: ins.map(i => i.nombre),
            datasets: [
                { label: 'Existencia actual', data: ins.map(i => Number(i.existencia_actual)), backgroundColor: '#2e7d32' },
                { label: 'Stock mínimo', data: ins.map(i => Number(i.stock_minimo)), backgroundColor: '#c62828' }
            ]
        }
    }));
}

// ==========================================
// MÓDULO 2: MÉTODOS FORMALES DE APOYO A DECISIONES
// ==========================================
function renderManagerBox(ig) {
    if (!ig) return '';
    return `
        <div style="margin-top:14px;padding:14px 16px;border-radius:10px;background:rgba(255,148,27,0.10);border-left:4px solid #ff941b;">
            <strong style="display:block;color:#ff941b;margin-bottom:6px;">Interpretación Gerencial (¿Qué significa para Don Cheto Wings?)</strong>
            <p style="margin:0 0 8px;font-size:0.92rem;"><strong>En palabras simples:</strong> ${esc(ig.que_significa)}</p>
            <p style="margin:0 0 8px;font-size:0.92rem;"><strong>Diagnóstico del negocio:</strong> ${esc(ig.lectura_negocio)}</p>
            <p style="margin:0;font-size:0.92rem;color:#34d399;"><strong>Decisión recomendada:</strong> ${esc(ig.decision_recomendada)}</p>
        </div>
    `;
}

function sadMethodsPage() {
    return `
    ${section('1. Simulación de Monte Carlo (Proyección Calibrada de Ingresos y Utilidad)', `
        <form id="mcForm" class="form-grid">
            <label>Iteraciones (escenarios)<input name="iteraciones" type="number" min="100" max="50000" value="10000" required></label>
            <label>Horizonte (días)<input name="dias" type="number" min="1" max="365" value="30" required></label>
            <button class="btn primary" type="submit">Ejecutar Simulación</button>
        </form>
        <div id="mcResult" style="margin-top:16px;"></div>
        <canvas id="chartMonteCarlo" height="120" style="margin-top:12px;display:none;"></canvas>
    `)}
    <div class="two-col">
        ${section('2. Análisis de Correlación de Pearson', `
            <p class="hint">Evalúa la relación estadística lineal entre volumen de pedidos, descuentos otorgados e ingresos diarios reales en MySQL.</p>
            <button class="btn primary" id="btnPearson">Calcular Correlación de Pearson</button>
            <div id="pearsonResult" style="margin-top:16px;"></div>
            <canvas id="chartPearson" height="180" style="margin-top:12px;display:none;"></canvas>
        `)}
        ${section('3. Matriz de Riesgos Operativos (Probabilidad × Impacto)', `
            <p class="hint">Audita existencias críticas de insumos, tiempos de preparación en cocina y quiebres de stock en menú.</p>
            <button class="btn primary" id="btnRiesgos">Evaluar Matriz de Riesgos</button>
            <div id="riesgosResult" style="margin-top:16px;"></div>
        `)}
    </div>`;
}

// ==========================================
// MÓDULO 3: CHATBOT ASISTENTE DE IA
// ==========================================
function chatbotPage() {
    const msgsHtml = chatHistory.map(m => `
        <div style="margin-bottom:12px;padding:12px 14px;border-radius:10px;max-width:85%;${m.role === 'user'
            ? 'margin-left:auto;background:#ff941b;color:#111;font-weight:500;'
            : 'background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.12);white-space:pre-wrap;'}">
            <small class="muted" style="display:block;margin-bottom:4px;${m.role === 'user' ? 'color:#222;' : ''}">${m.role === 'user' ? esc(me.nombre) : 'Asistente IA · Don Cheto SAD'}</small>
            ${esc(m.text)}
        </div>
    `).join('');

    return section('Asistente Estratégico con Inteligencia Artificial', `
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px;">
            <button type="button" class="btn small secondary" data-quick-ask="¿Cuál es el estado actual de ventas e inventario crítico?">Estado de ventas e inventario</button>
            <button type="button" class="btn small secondary" data-quick-ask="¿Qué decisiones recomiendas según los últimos análisis SAD ejecutados?">Recomendaciones estratégicas SAD</button>
            <button type="button" class="btn small secondary" data-quick-ask="¿Qué insumos debemos resurtir con mayor urgencia esta semana?">Prioridad de compras</button>
        </div>
        <div id="chatBox" style="height:360px;overflow-y:auto;padding:14px;border:1px solid rgba(255,255,255,0.12);border-radius:10px;margin-bottom:14px;background:rgba(0,0,0,0.2);">
            ${msgsHtml}
        </div>
        <form id="chatForm" style="display:flex;gap:10px;">
            <input id="chatInput" name="pregunta" placeholder="Escribe tu consulta gerencial para el asistente IA..." required style="flex:1;">
            <button class="btn primary" type="submit" id="chatSubmitBtn">Enviar consulta</button>
        </form>
    `);
}

function scrollChatBottom() {
    const box = $('chatBox');
    if (box) box.scrollTop = box.scrollHeight;
}

// ==========================================
// MÓDULOS OPERATIVOS
// ==========================================
function productsPage() {
    return section('Agregar producto', `<form id="productForm" class="form-grid"><label>Nombre<input name="nombre" required maxlength="120"></label><label>Categoría<input name="categoria" required value="Alitas"></label><label>Precio<input name="precio" type="number" min="0" step="0.01" required></label><label>Costo estimado<input name="costo_estimado" type="number" min="0" step="0.01" value="0" required></label><label>Existencias<input name="stock" type="number" min="0" step="1" required></label><button class="btn primary">Guardar producto</button></form>`) +
        section('Inventario', table(['ID', 'Producto', 'Categoría', 'Precio', 'Costo', 'Stock', 'Estado', 'Acción'], products.map(p => `<tr><td>${p.id}</td><td>${esc(p.nombre)}</td><td>${esc(p.categoria)}</td><td>${money(p.precio)}</td><td>${money(p.costo_estimado)}</td><td>${p.stock}</td><td>${p.activo ? 'Activo' : 'Inactivo'}</td><td><div class="row"><button class="btn small" data-edit-product="${p.id}">Editar</button><button class="btn small danger" data-del-product="${p.id}">Eliminar</button></div></td></tr>`)));
}

function usersPage() {
    return section('Registrar empleado', `<form id="userForm" class="form-grid">
        <label>Nombre<input name="nombre" required></label>
        <label>Usuario<input name="usuario" required></label>
        <label>Contraseña (12+ caracteres)<input name="password" type="password" minlength="12" required autocomplete="new-password"></label>
        <label>Puesto / Rol
            <select name="rol">
                <option value="CAJERO">Cajero (Ventas y Cobros)</option>
                <option value="COCINERO">Cocinero (Preparación)</option>
                <option value="ADMIN">Administrador</option>
            </select>
        </label>
        <button class="btn primary">Crear empleado</button>
    </form>`) +
    section('Usuarios registrados', table(
        ['Nombre', 'Usuario', 'Puesto / Rol', 'Estado', 'Acción'],
        users.map(u => `<tr>
            <td>${esc(u.nombre)}</td>
            <td>${esc(u.usuario)}</td>
            <td>
                <select data-change-role="${u.id}" ${u.id === me.id ? 'disabled' : ''} style="padding:4px 8px;">
                    <option value="CAJERO" ${u.rol === 'CAJERO' || u.rol === 'EMPLEADO' ? 'selected' : ''}>Cajero (Cobros)</option>
                    <option value="COCINERO" ${u.rol === 'COCINERO' ? 'selected' : ''}>Cocinero</option>
                    <option value="ADMIN" ${u.rol === 'ADMIN' ? 'selected' : ''}>Administrador</option>
                </select>
            </td>
            <td>${u.activo ? 'Activo' : 'Inactivo'}</td>
            <td><div class="row">
                <button class="btn small" data-edit-user="${u.id}">Editar</button>
                <button class="btn small" data-toggle-user="${u.id}" data-active="${u.activo ? 0 : 1}" ${u.id === me.id ? 'disabled' : ''}>${u.activo ? 'Desactivar' : 'Activar'}</button>
                <button class="btn small danger" data-del-user="${u.id}" ${u.id === me.id ? 'disabled' : ''}>Eliminar</button>
            </div></td>
        </tr>`)
    ));
}

function reportsPage() {
    const fechaLocal = d => d.toLocaleDateString('en-CA'); // AAAA-MM-DD en la zona del navegador
    const hasta = fechaLocal(new Date());
    const desde = fechaLocal(new Date(Date.now() - 29 * 86400000));
    return section('Reporte de ventas', `
        <form class="form-grid" onsubmit="return false">
            <label>Desde<input type="date" id="repDesde" value="${desde}"></label>
            <label>Hasta<input type="date" id="repHasta" value="${hasta}"></label>
            <button type="button" class="btn primary" data-report="ventas">Descargar PDF de ventas</button>
        </form>
        <p class="hint">Incluye resumen, ventas por método de pago, ventas por día, productos vendidos y detalle de pedidos cobrados del periodo.</p>`) +
        section('Reporte de inventario', `
        <button type="button" class="btn primary" data-report="inventario">Descargar PDF de inventario</button>
        <p class="hint">Incluye insumos con alertas de reabastecimiento, productos del menú y los últimos movimientos del kardex.</p>`);
}

async function descargarReporte(tipo, btn) {
    const params = tipo === 'ventas' ? `?desde=${$('repDesde').value}&hasta=${$('repHasta').value}` : '';
    const textoOriginal = btn.textContent;
    btn.disabled = true;
    btn.textContent = 'Generando PDF…';
    try {
        const r = await fetch(`/api/reportes/${tipo}.pdf${params}`);
        if (r.status === 401) { location.href = '/'; return; }
        if (!r.ok) {
            let msg = 'No se pudo generar el reporte';
            try { msg = (await r.json()).error || msg; } catch {}
            throw Error(msg);
        }
        const blob = await r.blob();
        const cd = r.headers.get('Content-Disposition') || '';
        const nombre = (cd.match(/filename="?([^";]+)"?/) || [])[1] || `reporte_${tipo}.pdf`;
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = nombre;
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 10000);
        toast('Reporte descargado: ' + nombre);
    } finally {
        btn.disabled = false;
        btn.textContent = textoOriginal;
    }
}

async function eliminarRegistro(ruta, mensajeConfirmar, mensajeOk) {
    if (!confirm(mensajeConfirmar + '\n\nEsta acción no se puede deshacer.')) return;
    await api(ruta, { method: 'DELETE' });
    toast(mensajeOk);
    await refresh();
    await render();
}

function clientsPage() {
    return section('Registrar cliente', `<form id="clientForm" class="form-grid"><label>Nombre<input name="nombre" required></label><label>Teléfono<input name="telefono"></label><label>Correo<input name="correo" type="email"></label><button class="btn primary">Guardar cliente</button></form>`) +
        section('Clientes registrados', table(['ID', 'Nombre', 'Teléfono', 'Correo', 'Acción'], customers.map(c => `<tr><td>${c.id}</td><td>${esc(c.nombre)}</td><td>${esc(c.telefono || '—')}</td><td>${esc(c.correo || '—')}</td><td><div class="row"><button class="btn small" data-edit-client="${c.id}">Editar</button>${me.rol === 'ADMIN' ? `<button class="btn small danger" data-del-client="${c.id}">Eliminar</button>` : ''}</div></td></tr>`)));
}

function newOrderPage() {
    const available = products.filter(p => p.activo && p.stock > 0);
    const opts = available.map(p => `<option value="${p.id}">${esc(p.nombre)} · ${money(p.precio)} · stock ${p.stock}</option>`).join('');
    const clientOpts = customers.map(c => `<option value="${c.id}">${esc(c.nombre)}</option>`).join('');
    const promoOpts = promociones.map(pr => `<option value="${pr.id}">${esc(pr.nombre)} (${Number(pr.porcentaje_descuento)}% desc.)</option>`).join('');
    const total = cart.reduce((s, x) => s + x.precio * x.cantidad, 0);
    return `<div class="two-col">${section('Seleccionar productos', `<form id="addItemForm" class="form-grid"><label>Producto<select name="producto_id" required>${opts}</select></label><label>Cantidad<input name="cantidad" type="number" min="1" value="1" required></label><button class="btn secondary" ${available.length ? '' : 'disabled'}>Agregar al pedido</button></form><p class="hint">Al confirmar, el sistema descuenta existencias del menú e insumos de cocina según su receta.</p>`)}${section('Pedido actual', `${table(['Producto', 'Cantidad', 'Subtotal', ''], cart.map((x, i) => `<tr><td>${esc(x.nombre)}</td><td>${x.cantidad}</td><td>${money(x.precio * x.cantidad)}</td><td><button class="btn small" data-remove="${i}">Quitar</button></td></tr>`))}<p class="total">${money(total)}</p><form id="orderForm" class="form-grid"><label>Cliente (opcional)<select name="cliente_id"><option value="">Venta de mostrador</option>${clientOpts}</select></label><label>Promoción aplicable<select name="promocion_id"><option value="">Sin promoción</option>${promoOpts}</select></label><button class="btn primary" ${cart.length ? '' : 'disabled'}>Confirmar pedido y enviar a cocina</button></form>`)}</div>`;
}

function ordersTable(list) {
    return table(['Folio', 'Fecha', 'Cliente', 'Cajero', 'Estado', 'Total', 'Pago', 'Acciones'], list.map(p => `<tr><td>#${p.id}</td><td>${date(p.creado_en)}</td><td>${esc(p.cliente || 'Mostrador')}</td><td>${esc(p.cajero)}</td><td>${stateTag(p)}</td><td>${money(p.total)}${Number(p.descuento) > 0 ? `<br><small class="muted">Desc: -${money(p.descuento)}</small>` : ''}</td><td>${p.pagado ? '<span class="tag green">Pagado</span>' : '<span class="tag red">Pendiente</span>'}</td><td><div class="row"><button class="btn small" data-ticket="${p.id}">Ticket</button>${!p.pagado ? `<button class="btn small primary" data-pay="${p.id}">Cobrar</button>` : ''}</div></td></tr>`));
}

function ordersPage() {
    return section('Historial de pedidos y ventas', ordersTable(orders));
}

async function cashPage() {
    const s = await api('/resumen');
    return `<div class="cards">${[['Ventas de hoy', s.ventas], ['Total cobrado', money(s.total)], ['Efectivo', money(s.efectivo)], ['Tarjeta', money(s.tarjeta)], ['Transferencia', money(s.transferencia)]].map(([a, b]) => `<div class="card"><span class="muted">${a}</span><div class="number">${b}</div></div>`).join('')}</div>${section('Resumen de caja', `<p>Este módulo muestra los cobros registrados hoy según tu perfil.</p><button class="btn secondary" id="printCash">Imprimir resumen</button>`)}`;
}

function kitchenPage() {
    const active = orders.filter(p => p.estado !== 'ENTREGADO');
    const esCocinero = me.rol === 'COCINERO';

    return section(
        esCocinero ? 'Pedidos en cocina (Control de preparación)' : 'Monitor de cocina (Solo lectura)',
        table(
            esCocinero
                ? ['Folio', 'Hora', 'Estado', 'Artículos', 'Siguiente paso']
                : ['Folio', 'Hora', 'Estado actual', 'Artículos'],
            active.map(p => {
                const next = { PENDIENTE: 'PREPARANDO', PREPARANDO: 'LISTO', LISTO: 'ENTREGADO' }[p.estado];
                if (!esCocinero) {
                    return `<tr>
                        <td>#${p.id}</td>
                        <td>${date(p.creado_en)}</td>
                        <td>${stateTag(p)}</td>
                        <td><button class="btn small" data-detail="${p.id}">Ver detalle</button></td>
                    </tr>`;
                }
                return `<tr>
                    <td>#${p.id}</td>
                    <td>${date(p.creado_en)}</td>
                    <td>${stateTag(p)}</td>
                    <td><button class="btn small" data-detail="${p.id}">Ver detalle</button></td>
                    <td>${next ? `<button class="btn primary small" data-state="${p.id}" data-next="${next}">${next === 'PREPARANDO' ? 'Iniciar preparación' : next === 'LISTO' ? 'Marcar listo' : 'Marcar entregado'}</button>` : ''}</td>
                </tr>`;
            })
        ),
        `<button class="btn" id="refresh">Actualizar</button>`
    );
}

async function showTicket(id) {
    const d = await api('/pedidos/' + id);
    const p = d.pedido;
    const logo = new URL('/img/logo-doncheto.png', window.location.origin).href;
    const fondo = new URL('/img/doncheto.png', window.location.origin).href;

    const html = `<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Ticket #${p.id} - Don Cheto Wings</title>
<style>
*{box-sizing:border-box}body{font-family:Arial,sans-serif;margin:0;padding:30px 10px;background:#f2f2f2;color:#111;font-size:13px}
.ticket{width:340px;max-width:100%;min-height:650px;margin:0 auto;padding:20px;background-color:#ffdfb7;background-image:linear-gradient(rgba(255,255,255,.70),rgba(255,255,255,.70)),url("${fondo}");background-position:center;background-repeat:no-repeat;background-size:cover;border-radius:10px;box-shadow:0 5px 25px rgba(0,0,0,.15)}
.encabezado{text-align:center}.logo{width:115px;height:115px;object-fit:contain;display:block;margin:0 auto 8px}h2{font-size:20px;margin:5px 0;color:#111}.subtitulo{font-size:12px;color:#333;margin-top:5px}
.separador{border:none;border-top:1px dashed #555;margin:15px 0}.datos{line-height:1.8;color:#111}table{width:100%;border-collapse:collapse;margin-top:10px}td{padding:8px 2px;border-bottom:1px solid rgba(0,0,0,.25);vertical-align:top}td:last-child{text-align:right;white-space:nowrap}
.total{display:flex;justify-content:space-between;font-size:18px;font-weight:bold;margin:20px 0}.pie{text-align:center;margin-top:25px}.pie p{margin-top:10px}
.imprimir{display:block;width:100%;padding:12px;background:#ff941b;color:#111;border:none;border-radius:8px;font-size:14px;font-weight:bold;cursor:pointer;margin-top:25px}.imprimir:hover{background:#ffad40}
@media print{@page{margin:4mm}body{margin:0;padding:0;background:#fff}.ticket{width:100%;max-width:340px;min-height:0;margin:0 auto;padding:10px;border-radius:0;box-shadow:none;-webkit-print-color-adjust:exact;print-color-adjust:exact}.imprimir{display:none}}
</style></head><body><div class="ticket"><div class="encabezado"><img class="logo" src="${logo}" alt="Logo Don Cheto"><h2>DON CHETO WINGS</h2><div class="subtitulo">Ticket de compra</div></div><hr class="separador"><div class="datos"><strong>Pedido #${p.id}</strong><br>Fecha: ${date(p.creado_en)}<br>Estado: ${esc(p.estado)}<br>Pago: ${p.pagado ? 'PAGADO' : 'PENDIENTE'}</div><hr class="separador"><table><tbody>${d.items.map(x => `<tr><td>${esc(x.nombre)} × ${x.cantidad}</td><td>${money(x.subtotal)}</td></tr>`).join('')}</tbody></table>${Number(p.descuento) > 0 ? `<div class="datos" style="margin-top:10px;">Descuento aplicado: -${money(p.descuento)}</div>` : ''}<div class="total"><span>TOTAL:</span><span>${money(p.total)}</span></div>${p.pagado ? `<div class="datos">Método: ${esc(p.metodo_pago)}<br>Recibido: ${money(p.recibido)}<br>Cambio: ${money(p.cambio)}</div>` : ''}<hr class="separador"><div class="pie"><strong>¡Gracias por tu compra!</strong><p>¡Vuelve pronto!</p></div><button class="imprimir" onclick="window.print()">Imprimir ticket</button></div></body></html>`;

    const w = window.open('', '_blank');
    if (!w) { toast('Permite ventanas emergentes para imprimir'); return; }
    w.document.write(html);
    w.document.close();
}

async function navigate(p) {
    page = p;
    await refresh();
    await render();
}

$('nav').addEventListener('click', e => {
    const b = e.target.closest('[data-page]');
    if (b) navigate(b.dataset.page).catch(err => toast(err.message));
});

$('logout').addEventListener('click', async () => {
    try { await api('/logout', { method: 'POST' }); location.href = '/'; } catch (e) { toast(e.message); }
});

async function sendChatQuestion(pregunta) {
    chatHistory.push({ role: 'user', text: pregunta });
    $('view').innerHTML = chatbotPage();
    scrollChatBottom();
    const btn = $('chatSubmitBtn');
    if (btn) { btn.disabled = true; btn.textContent = 'Analizando...'; }
    try {
        const res = await api('/chatbot', { method: 'POST', body: JSON.stringify({ pregunta }) });
        chatHistory.push({ role: 'bot', text: res.respuesta });
    } catch (err) {
        chatHistory.push({ role: 'bot', text: 'Error: ' + err.message });
    }
    $('view').innerHTML = chatbotPage();
    scrollChatBottom();
}

$('view').addEventListener('change', async e => {
    const sel = e.target.closest('[data-change-role]');
    if (!sel) return;
    try {
        await api('/usuarios/' + sel.dataset.changeRole + '/rol', {
            method: 'PATCH',
            body: JSON.stringify({ rol: sel.value })
        });
        toast('Puesto del empleado actualizado');
        await refresh();
        await render();
    } catch (err) {
        toast(err.message);
        await render();
    }
});

$('view').addEventListener('submit', async e => {
    e.preventDefault();
    const f = e.target;
    const data = formData(f);
    try {
        if (f.id === 'mcForm') {
            const res = await api('/sad/montecarlo', { method: 'POST', body: JSON.stringify({ iteraciones: Number(data.iteraciones), dias: Number(data.dias) }) });
            $('mcResult').innerHTML = `
                <div class="cards">
                    <div class="card"><span class="muted">Escenario Pesimista (P10)</span><div class="number">${money(res.ingreso_pesimista_p10)}</div></div>
                    <div class="card"><span class="muted">Ingreso Esperado (Media)</span><div class="number">${money(res.ingreso_esperado)}</div></div>
                    <div class="card"><span class="muted">Escenario Optimista (P90)</span><div class="number">${money(res.ingreso_optimista_p90)}</div></div>
                    <div class="card"><span class="muted">Utilidad Neta Estimada (${res.margen_estimado_pct}%)</span><div class="number">${money(res.utilidad_esperada)}</div></div>
                </div>
                ${renderManagerBox(res.interpretacion_gerencial)}
                <p style="margin-top:10px;"><strong>Conclusión SAD:</strong> ${esc(res.resumen)}</p>`;
            const canvas = $('chartMonteCarlo');
            canvas.style.display = 'block';
            if (typeof Chart !== 'undefined') {
                activeCharts.push(new Chart(canvas, {
                    type: 'bar',
                    data: {
                        labels: res.histograma.limites.slice(0, -1).map(v => '$' + v.toLocaleString('es-MX')),
                        datasets: [{ label: 'Frecuencia de escenarios simulados', data: res.histograma.conteos, backgroundColor: '#ff941b' }]
                    }
                }));
            }
            toast('Simulación Monte Carlo guardada en historial SAD');
            return;
        }
        if (f.id === 'chatForm') {
            if (!data.pregunta.trim()) return;
            await sendChatQuestion(data.pregunta.trim());
            return;
        }
        if (f.id === 'productForm') await api('/productos', { method: 'POST', body: JSON.stringify(data) });
        if (f.id === 'userForm') await api('/usuarios', { method: 'POST', body: JSON.stringify(data) });
        if (f.id === 'clientForm') await api('/clientes', { method: 'POST', body: JSON.stringify(data) });
        if (f.id === 'addItemForm') {
            const p = products.find(p => p.id === Number(data.producto_id));
            const qty = Number(data.cantidad);
            if (!p || !Number.isInteger(qty) || qty < 1) throw Error('Cantidad inválida');
            const prev = cart.find(x => x.producto_id === p.id);
            if ((prev?.cantidad || 0) + qty > p.stock) throw Error('No hay existencias suficientes');
            if (prev) prev.cantidad += qty;
            else cart.push({ producto_id: p.id, nombre: p.nombre, precio: p.precio, cantidad: qty });
            await render();
            return;
        }
        if (f.id === 'orderForm') {
            const result = await api('/pedidos', {
                method: 'POST',
                body: JSON.stringify({
                    cliente_id: data.cliente_id ? Number(data.cliente_id) : null,
                    promocion_id: data.promocion_id ? Number(data.promocion_id) : null,
                    items: cart.map(({ producto_id, cantidad }) => ({ producto_id, cantidad }))
                })
            });
            cart = [];
            toast('Pedido #' + result.id + ' registrado (insumos descontados)');
            await navigate('ventas');
            return;
        }
        toast('Registro guardado');
        await refresh();
        await render();
    } catch (err) {
        toast(err.message);
    }
});

$('view').addEventListener('click', async e => {
    const b = e.target.closest('button');
    if (!b) return;
    try {
        if (b.id === 'clearDashFilter') {
       selectedCategory = null;
await recargarDashboard();
return;
        }
        if (b.id === 'btnPearson') {
            const res = await api('/sad/pearson');
            $('pearsonResult').innerHTML = `
                <p><strong>Fuente:</strong> ${esc(res.fuente)} (${res.muestras} días analizados)</p>
                <p><strong>Pedidos vs Ventas:</strong> ${esc(res.interpretacion_pedidos)}</p>
                <p><strong>Descuentos vs Ventas:</strong> ${esc(res.interpretacion_descuento)}</p>
                ${renderManagerBox(res.interpretacion_gerencial)}`;
            const canvas = $('chartPearson');
            canvas.style.display = 'block';
            if (typeof Chart !== 'undefined') {
                activeCharts.push(new Chart(canvas, {
                    type: 'scatter',
                    data: {
                        datasets: [{ label: 'Pedidos diarios vs Ingresos ($)', data: res.puntos_dispersion, backgroundColor: '#ff941b' }]
                    }
                }));
            }
            toast('Correlación de Pearson calculada');
            return;
        }
        if (b.id === 'btnRiesgos') {
            const res = await api('/sad/riesgos');
            $('riesgosResult').innerHTML = table(
                ['Factor de Riesgo', 'P×I', 'Severidad', 'Acción de Mitigación'],
                res.riesgos.map(r => `<tr>
                    <td><strong>${esc(r.factor)}</strong><br><small class="muted">${esc(r.categoria)}</small></td>
                    <td>${r.probabilidad}×${r.impacto} = <strong>${r.nivel}</strong></td>
                    <td><span class="tag ${r.severidad === 'CRÍTICO' ? 'red' : r.severidad === 'ALTO' ? 'orange' : 'green'}">${esc(r.severidad)}</span></td>
                    <td>${esc(r.mitigacion)}</td>
                </tr>`)
            ) + renderManagerBox(res.interpretacion_gerencial);
            toast('Matriz de Riesgos evaluada');
            return;
        }
        if (b.dataset.quickAsk) {
            await sendChatQuestion(b.dataset.quickAsk);
            return;
        }
        if (b.dataset.remove !== undefined) { cart.splice(Number(b.dataset.remove), 1); await render(); }
        if (b.dataset.ticket) await showTicket(b.dataset.ticket);
        if (b.dataset.detail) { const d = await api('/pedidos/' + b.dataset.detail); alert('Pedido #' + d.pedido.id + '\n' + d.items.map(x => x.nombre + ' × ' + x.cantidad).join('\n')); }
        if (b.dataset.state) { await api('/pedidos/' + b.dataset.state + '/estado', { method: 'PATCH', body: JSON.stringify({ estado: b.dataset.next }) }); toast('Estado actualizado'); await refresh(); await render(); }
        if (b.dataset.pay) {
            const p = orders.find(x => x.id === Number(b.dataset.pay));
            const modal = document.getElementById('payModal');
            const select = document.getElementById('payMethodSelect');
            const cashBox = document.getElementById('payCashBox');
            const inputRec = document.getElementById('payReceivedInput');
            const changeLbl = document.getElementById('payChangeLabel');

            document.getElementById('payOrderNum').textContent = '#' + p.id;
            document.getElementById('payTotalLabel').textContent = 'Total a cobrar: ' + money(p.total);
            select.value = 'EFECTIVO';
            cashBox.style.display = 'block';
            inputRec.value = Number(p.total).toFixed(2);
            changeLbl.textContent = 'Cambio: ' + money(0);
            modal.style.display = 'flex';

            const actualizarCambio = () => {
                const dif = Number(inputRec.value || 0) - Number(p.total);
                changeLbl.textContent = dif >= 0
                    ? 'Cambio: ' + money(dif)
                    : 'Faltan: ' + money(Math.abs(dif));
                changeLbl.style.color = dif >= 0 ? '#38bdf8' : '#f87171';
            };

            select.onchange = () => {
                if (select.value === 'EFECTIVO') {
                    cashBox.style.display = 'block';
                    inputRec.value = Number(p.total).toFixed(2);
                    actualizarCambio();
                } else {
                    cashBox.style.display = 'none';
                }
            };
            inputRec.oninput = actualizarCambio;

            document.getElementById('payCancelBtn').onclick = () => { modal.style.display = 'none'; };

            document.getElementById('payConfirmBtn').onclick = async () => {
                try {
                    const m = select.value;
                    const recibido = m === 'EFECTIVO' ? Number(inputRec.value) : Number(p.total);
                    if (m === 'EFECTIVO' && recibido < Number(p.total)) {
                        throw Error('El monto recibido es menor al total');
                    }
                    const res = await api('/pedidos/' + p.id + '/pagar', {
                        method: 'POST',
                        body: JSON.stringify({ metodo: m, recibido: recibido })
                    });
                    modal.style.display = 'none';
                    toast(m === 'EFECTIVO'
                        ? 'Pedido #' + p.id + ' cobrado · Cambio: ' + money(res.cambio)
                        : 'Pedido #' + p.id + ' cobrado con ' + m);
                    await refresh();
                    await render();
                } catch (err) { toast(err.message); }
            };
        }
        if (b.dataset.toggleUser) {
            if (!confirm('¿Cambiar estado del empleado?')) return;
            await api('/usuarios/' + b.dataset.toggleUser + '/activo', { method: 'PATCH', body: JSON.stringify({ activo: Number(b.dataset.active) }) });
            await refresh();
            await render();
        }
        if (b.dataset.editUser) {
            const u = users.find(x => x.id === Number(b.dataset.editUser));
            if (!u) return;
            const nombre = prompt('Nombre completo del empleado', u.nombre); if (nombre === null) return;
            const usuario = prompt('Nombre de usuario (login)', u.usuario); if (usuario === null) return;
            const rol = prompt('Rol (ADMIN, CAJERO, COCINERO)', u.rol); if (rol === null) return;
            const password = prompt('Nueva contraseña (déjala vacía para conservar la actual, mín. 6 si la cambias)', '');
            if (password === null) return;

            await api('/usuarios/' + u.id, {
                method: 'PUT',
                body: JSON.stringify({
                    nombre: nombre.trim(),
                    usuario: usuario.trim(),
                    rol: rol.trim().toUpperCase(),
                    password: password
                })
            });
            toast('Datos del empleado actualizados');
            await refresh();
            await render();
            return;
        }
        if (b.dataset.editClient) {
            const c = customers.find(x => x.id === Number(b.dataset.editClient));
            if (!c) return;
            const nombre = prompt('Nombre del cliente', c.nombre); if (nombre === null) return;
            const telefono = prompt('Teléfono', c.telefono || ''); if (telefono === null) return;
            const correo = prompt('Correo electrónico', c.correo || ''); if (correo === null) return;

            await api('/clientes/' + c.id, {
                method: 'PUT',
                body: JSON.stringify({
                    nombre: nombre.trim(),
                    telefono: telefono.trim(),
                    correo: correo.trim()
                })
            });
            toast('Datos del cliente actualizados');
            await refresh();
            await render();
            return;
        }
        if (b.dataset.editProduct) {
            const p = products.find(x => x.id === Number(b.dataset.editProduct));
            const nombre = prompt('Nombre', p.nombre); if (nombre === null) return;
            const categoria = prompt('Categoría', p.categoria); if (categoria === null) return;
            const precio = prompt('Precio', p.precio); if (precio === null) return;
            const costo = prompt('Costo estimado', p.costo_estimado); if (costo === null) return;
            const stock = prompt('Existencias', p.stock); if (stock === null) return;
            const activo = confirm('¿Mantener producto activo?') ? 1 : 0;
            await api('/productos/' + p.id, { method: 'PUT', body: JSON.stringify({ nombre, categoria, precio: Number(precio), costo_estimado: Number(costo), stock: Number(stock), activo }) });
            toast('Producto actualizado');
            await refresh();
            await render();
        }
        if (b.dataset.report) { await descargarReporte(b.dataset.report, b); return; }
        if (b.dataset.delProduct) {
            const p = products.find(x => x.id === Number(b.dataset.delProduct));
            await eliminarRegistro('/productos/' + b.dataset.delProduct, `¿Eliminar el producto "${p ? p.nombre : ''}"?`, 'Producto eliminado');
            return;
        }
        if (b.dataset.delUser) {
            const u = users.find(x => x.id === Number(b.dataset.delUser));
            await eliminarRegistro('/usuarios/' + b.dataset.delUser, `¿Eliminar al empleado "${u ? u.nombre : ''}"?`, 'Empleado eliminado');
            return;
        }
        if (b.dataset.delClient) {
            const c = customers.find(x => x.id === Number(b.dataset.delClient));
            await eliminarRegistro('/clientes/' + b.dataset.delClient, `¿Eliminar al cliente "${c ? c.nombre : ''}"? Sus pedidos se conservan sin cliente asignado.`, 'Cliente eliminado');
            return;
        }
        if (b.dataset.delInsumo) {
            const i = insumos.find(x => x.id === Number(b.dataset.delInsumo));
            await eliminarRegistro('/insumos/' + b.dataset.delInsumo, `¿Eliminar el insumo "${i ? i.nombre : ''}"? También se quitará de las recetas.`, 'Insumo eliminado');
            return;
        }
        if (b.dataset.delReceta) {
            await eliminarRegistro('/recetas/' + b.dataset.delReceta, '¿Quitar este insumo de la receta del platillo?', 'Insumo quitado de la receta');
            return;
        }
        if (b.id === 'refresh') { await refresh(); await render(); }
        if (b.id === 'printCash') window.print();
    } catch (err) { toast(err.message); }
});

(async () => {
    try {
        me = await api('/me');
        if (me.rol === 'COCINERO') page = 'cocina';
        if (me.rol === 'CAJERO' || me.rol === 'EMPLEADO') page = 'nueva';
        await refresh();
        await render();
    } catch (e) { toast(e.message); }
})();
