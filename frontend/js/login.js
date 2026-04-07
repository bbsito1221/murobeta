const API_URL = "http://localhost:8000";

function mostrarTab(tab) {
    const loginForm = document.getElementById('login-form');
    const registroForm = document.getElementById('registro-form');
    const tabs = document.querySelectorAll('.tab-btn');
    
    if (tab === 'login') {
        loginForm.classList.add('active');
        registroForm.classList.remove('active');
        tabs[0].classList.add('active');
        tabs[1].classList.remove('active');
    } else {
        loginForm.classList.remove('active');
        registroForm.classList.add('active');
        tabs[0].classList.remove('active');
        tabs[1].classList.add('active');
    }
}

function mostrarError(elementId, mensaje) {
    const errorDiv = document.getElementById(elementId);
    errorDiv.textContent = mensaje;
    setTimeout(() => {
        errorDiv.textContent = '';
    }, 5000);
}

function guardarToken(token, usuarioId, email, rol) {
    localStorage.setItem('token', token);
    localStorage.setItem('usuario_id', usuarioId);
    localStorage.setItem('email', email);
    localStorage.setItem('rol', rol);
}

document.getElementById('login').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;
    
    try {
        const response = await fetch(`${API_URL}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            guardarToken(data.access_token, data.usuario_id, data.email, data.rol);
            window.location.href = 'pages/dashboard.html';
        } else {
            mostrarError('login-error', data.detail || 'Error al iniciar sesión');
        }
    } catch (error) {
        mostrarError('login-error', 'Error de conexión con el servidor');
    }
});

document.getElementById('registro').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const usuarioData = {
        email: document.getElementById('reg-email').value,
        password: document.getElementById('reg-password').value,
        rut: document.getElementById('reg-rut').value,
        primer_nombre: document.getElementById('reg-primer-nombre').value,
        segundo_nombre: document.getElementById('reg-segundo-nombre').value || null,
        apellido_paterno: document.getElementById('reg-apellido-paterno').value,
        apellido_materno: document.getElementById('reg-apellido-materno').value || null,
        rol: document.getElementById('reg-rol').value
    };
    
    try {
        const response = await fetch(`${API_URL}/registro`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(usuarioData)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert('Registro exitoso. Ahora puedes iniciar sesión.');
            mostrarTab('login');
            document.getElementById('registro').reset();
        } else {
            mostrarError('registro-error', data.detail || 'Error al registrarse');
        }
    } catch (error) {
        mostrarError('registro-error', 'Error de conexión con el servidor');
    }
});