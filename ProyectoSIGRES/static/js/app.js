/**
 * SIGRES - Sistema Integrado de Gesti\u00f3n de Reservas de Salas
 * JavaScript principal para funcionalidad global
 */

// Utilidad para obtener el CSRF token de Django
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Configurar CSRF para todas las peticiones AJAX
const csrftoken = getCookie('csrftoken');

// Auto-cerrar alertas despu\u00e9s de 5 segundos
document.addEventListener('DOMContentLoaded', function () {
    const alerts = document.querySelectorAll('.alert[data-autoclose="true"]');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });
});

// Confirmaci\u00f3n antes de eliminar/cancelar
function confirmarAccion(mensaje) {
    return confirm(mensaje || '\u00bfEst\u00e1 seguro de realizar esta acci\u00f3n?');
}

// Mostrar spinner durante carga
function mostrarSpinner(elemento) {
    if (elemento) {
        elemento.innerHTML = '<div class="spinner"></div>';
        elemento.disabled = true;
    }
}

// Validaci\u00f3n de formularios en tiempo real
document.addEventListener('DOMContentLoaded', function () {
    const forms = document.querySelectorAll('form[data-validate]');
    forms.forEach(form => {
        form.addEventListener('submit', function (e) {
            const requiredFields = form.querySelectorAll('[required]');
            let valid = true;

            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    valid = false;
                    field.classList.add('error');
                    field.focus();
                } else {
                    field.classList.remove('error');
                }
            });

            if (!valid) {
                e.preventDefault();
                alert('Por favor complete todos los campos obligatorios');
            }
        });
    });
});

document.addEventListener('DOMContentLoaded', function () {
    const ua = navigator.userAgent.toLowerCase();
    const vendor = (navigator.vendor || '').toLowerCase();
    const isSafari = vendor.includes('apple') && ua.includes('safari') &&
        !ua.includes('crios') && !ua.includes('fxios') && !ua.includes('edgios') && !ua.includes('chrome') && !ua.includes('android');
    if (!isSafari) return;
    const timeInputs = document.querySelectorAll('input[type="time"]');
    timeInputs.forEach(input => {
        if (input.dataset.enhanced === '1') return;
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'time-picker-btn';
        btn.textContent = 'Elegir hora';
        btn.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();
            abrirSelectorHora(input, e);
        });
        input.insertAdjacentElement('afterend', btn);
        input.dataset.enhanced = '1';
    });
});

function abrirSelectorHora(input, triggerEvent) {
    const existing = document.querySelector('.time-picker-popover');
    if (existing) document.body.removeChild(existing);
    const rect = input.getBoundingClientRect();
    const minAttr = input.getAttribute('min') || '00:00';
    const maxAttr = input.getAttribute('max') || '23:59';
    const stepSec = parseInt(input.getAttribute('step') || '900');
    const minH = parseInt(minAttr.split(':')[0]);
    const minM = parseInt(minAttr.split(':')[1]);
    const maxH = parseInt(maxAttr.split(':')[0]);
    const maxM = parseInt(maxAttr.split(':')[1]);
    const current = input.value || minAttr;
    const curH = parseInt(current.split(':')[0]);
    const curM = parseInt(current.split(':')[1]);
    const pop = document.createElement('div');
    pop.className = 'time-picker-popover';
    const hourSel = document.createElement('select');
    const minSel = document.createElement('select');
    const ok = document.createElement('button');
    const cancel = document.createElement('button');
    ok.type = 'button';
    cancel.type = 'button';
    ok.className = 'btn';
    cancel.className = 'btn btn-secondary';
    ok.textContent = 'Establecer';
    cancel.textContent = 'Cerrar';
    for (let h = minH; h <= maxH; h++) {
        const opt = document.createElement('option');
        opt.value = h.toString().padStart(2, '0');
        opt.textContent = opt.value;
        if (h === curH) opt.selected = true;
        hourSel.appendChild(opt);
    }
    function actualizarMinutos() {
        const hSel = parseInt(hourSel.value);
        minSel.innerHTML = '';
        let startM = 0;
        let endM = 59;
        if (hSel === minH) startM = minM;
        if (hSel === maxH) endM = maxM;
        const stepMin = Math.max(1, Math.floor(stepSec / 60));
        for (let m = startM - (startM % stepMin); m <= endM; m += stepMin) {
            const opt = document.createElement('option');
            opt.value = m.toString().padStart(2, '0');
            opt.textContent = opt.value;
            if (hSel === curH && m === curM) opt.selected = true;
            minSel.appendChild(opt);
        }
    }
    actualizarMinutos();
    hourSel.addEventListener('change', actualizarMinutos);
    ok.addEventListener('click', function () {
        const val = hourSel.value + ':' + minSel.value;
        input.value = val;
        input.dispatchEvent(new Event('change', { bubbles: true }));
        document.body.removeChild(pop);
    });
    cancel.addEventListener('click', function () {
        document.body.removeChild(pop);
    });
    pop.appendChild(hourSel);
    pop.appendChild(minSel);
    pop.appendChild(ok);
    pop.appendChild(cancel);
    document.body.appendChild(pop);
    pop.style.top = (rect.bottom + window.scrollY + 8) + 'px';
    pop.style.left = (rect.left + window.scrollX) + 'px';
    function cerrarSiFuera(e) {
        if (!pop.contains(e.target)) {
            document.body.contains(pop) && document.body.removeChild(pop);
            document.removeEventListener('mousedown', cerrarSiFuera);
            document.removeEventListener('keydown', cerrarEsc);
        }
    }
    function cerrarEsc(e) {
        if (e.key === 'Escape') cerrarSiFuera(e);
    }
    setTimeout(function () {
        document.addEventListener('mousedown', cerrarSiFuera);
        document.addEventListener('keydown', cerrarEsc);
    }, 0);
}

// Exportar funciones globales
window.SIGRES = {
    getCookie,
    csrftoken,
    confirmarAccion,
    mostrarSpinner
};
