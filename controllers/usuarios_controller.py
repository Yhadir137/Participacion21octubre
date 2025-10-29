from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.database import get_db_connection
from utils.helpers import login_required
from werkzeug.security import generate_password_hash

bp = Blueprint('usuarios_controller', __name__)

@bp.route('/')
@login_required
def index():
    """Muestra la lista de todos los usuarios registrados."""
    conn = get_db_connection()
    usuarios = conn.execute('SELECT id, usuario, correo, celular FROM usuarios').fetchall()
    conn.close()
    return render_template('usuarios/list.html', usuarios=usuarios)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    """Permite agregar un nuevo usuario (generalmente un administrador)."""
    if request.method == 'POST':
        usuario = request.form['usuario']
        correo = request.form['correo']
        celular = request.form['celular']
        contraseña = request.form['contraseña']
        
        conn = get_db_connection()
        try:
            hashed = generate_password_hash(contraseña)
            conn.execute('''
                INSERT INTO usuarios (usuario, correo, celular, contraseña)
                VALUES (?, ?, ?, ?)
            ''', (usuario, correo, celular, hashed))
            conn.commit()
            flash('Usuario agregado correctamente.')
            return redirect(url_for('usuarios_controller.index'))
        except Exception: # Manejo genérico de integridad (usuario/correo duplicado)
            flash('Error: El usuario o correo ya existen.')
        finally:
            conn.close()
            
    return render_template('usuarios/add.html')

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    conn = get_db_connection()
    usuario = conn.execute('SELECT * FROM usuarios WHERE id = ?', (id,)).fetchone()
    if not usuario:
        conn.close()
        flash('Usuario no encontrado.', 'danger')
        return redirect(url_for('usuarios_controller.index'))

    if request.method == 'POST':
        nuevo_usuario = request.form['usuario']
        correo = request.form['correo']
        celular = request.form['celular']

        try:
            conn.execute('''
                UPDATE usuarios
                SET usuario = ?, correo = ?, celular = ?
                WHERE id = ?
            ''', (nuevo_usuario, correo, celular, id))
            conn.commit()
            flash('Usuario actualizado correctamente.', 'success')
            return redirect(url_for('usuarios_controller.index'))
        except Exception:
            flash('Error al actualizar el usuario.', 'danger')
        finally:
            conn.close()
    
    conn.close()
    return render_template('usuarios/edit.html', usuario=usuario)

@bp.route('/delete/<int:id>', methods=['POST', 'GET'])
@login_required
def delete(id):
    conn = get_db_connection()
    usuario = conn.execute('SELECT * FROM usuarios WHERE id = ?', (id,)).fetchone()
    if not usuario:
        conn.close()
        flash('Usuario no encontrado.', 'danger')
        return redirect(url_for('usuarios_controller.index'))

    try:
        conn.execute('DELETE FROM usuarios WHERE id = ?', (id,))
        conn.commit()
        flash('Usuario eliminado correctamente.', 'success')
    except Exception:
        flash('Error al eliminar el usuario.', 'danger')
    finally:
        conn.close()

    return redirect(url_for('usuarios_controller.index'))
