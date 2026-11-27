from firebase_admin import auth
from pr_usuario.firebase_config import db


def sincronizar_usuario_firebase(usuario, password_plana=None):
    correo = (usuario.email or f"{usuario.username}@empleate.local").strip()
    nombre = f"{usuario.first_name} {usuario.last_name}".strip() or usuario.username
    activo = bool(usuario.estado)

    try:
        user_record = auth.get_user_by_email(correo)
        uid = user_record.uid
        auth.update_user(uid, display_name=nombre, disabled=not activo)
    except auth.UserNotFoundError:
        user_record = auth.create_user(
            email=correo,
            password=password_plana or "Empleate2026*",
            display_name=nombre,
            disabled=not activo
        )
        uid = user_record.uid

    db.collection('usuarios').document(uid).set({
        'uid': uid,
        'django_id': usuario.id,
        'username': usuario.username,
        'nombre': nombre,
        'correo': correo,
        'telefono': usuario.telefono or '',
        'direccion': usuario.direccion or '',
        'edad': usuario.edad or 0,
        'profesion_oficio': usuario.profesion_oficio or '',
        'rol': usuario.rol,       # 'candidato', 'empresa' o 'admin'
        'activo': activo
    }, merge=True)

    return uid


def eliminar_usuario_firebase(usuario):
    correo = (usuario.email or f"{usuario.username}@empleate.local").strip()
    try:
        user_record = auth.get_user_by_email(correo)
        uid = user_record.uid
        auth.delete_user(uid)
        db.collection('usuarios').document(uid).delete()
    except auth.UserNotFoundError:
        pass