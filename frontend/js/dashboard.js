const API_URL = "http://localhost:8000";

const token = localStorage.getItem('token');
if (!token) {
    window.location.href = 'index.html';
}

const email = localStorage.getItem('email');
const rol = localStorage.getItem('rol');
document.getElementById('user-info').innerHTML = `${email} (${rol})`;

function cerrarSesion() {
    localStorage.clear();
    window.location.href = '../index.html';
}

async function cargarPublicaciones() {
    try {
        const response = await fetch(`${API_URL}/publicaciones`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            const data = await response.json();
            mostrarPublicaciones(data.publicaciones);
        } else if (response.status === 401) {
            cerrarSesion();
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

function mostrarPublicaciones(publicaciones) {
    const container = document.getElementById('publicaciones-list');
    if (!publicaciones || publicaciones.length === 0) {
        container.innerHTML = '<p>No hay publicaciones aún.</p>';
        return;
    }

    container.innerHTML = publicaciones.map(pub => `
        <div class="publicacion">
            <div class="publicacion-autor">${pub.autor} (${pub.autor_rol})</div>
            <div class="publicacion-fecha">${new Date(pub.fecha).toLocaleString()}</div>
            <div class="publicacion-contenido">${pub.contenido}</div>
            <div><small>Tipo: ${pub.tipo} | Alcance: ${pub.alcance}</small></div>
        </div>
    `).join('');
}

async function crearPublicacion() {
    const contenido = document.getElementById('contenido').value;
    const tipo = document.getElementById('tipo').value;
    const alcance = document.getElementById('alcance').value;

    if (!contenido.trim()) {
        document.getElementById('pub-error').textContent = 'Escribe algo primero';
        return;
    }

    try {
        const response = await fetch(`${API_URL}/publicaciones`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ contenido, tipo, alcance, curso_id: null })
        });

        const data = await response.json();

        if (response.ok) {
            document.getElementById('pub-success').textContent = 'Publicación creada';
            document.getElementById('contenido').value = '';
            setTimeout(() => document.getElementById('pub-success').textContent = '', 3000);
            cargarPublicaciones();
        } else {
            document.getElementById('pub-error').textContent = data.detail || 'Error al publicar';
            setTimeout(() => document.getElementById('pub-error').textContent = '', 3000);
        }
    } catch (error) {
        document.getElementById('pub-error').textContent = 'Error de conexión';
    }
}

cargarPublicaciones();