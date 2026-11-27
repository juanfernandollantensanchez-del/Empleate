from django.shortcuts import render, redirect
from django.http import Http404
from pr_usuario.firebase_config import db


def _obtener_vacantes_firestore():
    docs = db.collection('vacantes').stream()
    vacantes = []
    for doc in docs:
        dato = doc.to_dict()
        dato['id'] = doc.id
        vacantes.append(dato)
    return vacantes


def inicio(request):
    vacantes = _obtener_vacantes_firestore()

    return render(
        request,
        'app_empleate/inicio.html',
        {'vacantes': vacantes}
    )


def crear_vacante(request):
    if request.method == 'POST':
        try:
            salario_valor = float(request.POST['salario'])
        except (ValueError, TypeError):
            salario_valor = 0

        db.collection('vacantes').add({
            'cargo': request.POST['cargo'],
            'categoria': request.POST['categoria'],
            'descripcion': request.POST['descripcion'],
            'salario': salario_valor,
            'empresa': request.POST['empresa']
        })

        return redirect('inicio')

    return render(
        request,
        'app_empleate/crear_vacante.html'
    )


def editar_vacante(request, id):
    doc_ref = db.collection('vacantes').document(str(id))
    doc = doc_ref.get()

    if not doc.exists:
        raise Http404("La vacante no existe")

    if request.method == 'POST':
        try:
            salario_valor = float(request.POST['salario'])
        except (ValueError, TypeError):
            salario_valor = 0

        doc_ref.update({
            'cargo': request.POST['cargo'],
            'categoria': request.POST['categoria'],
            'descripcion': request.POST['descripcion'],
            'salario': salario_valor,
            'empresa': request.POST['empresa']
        })

        return redirect('inicio')

    vacante = doc.to_dict()
    vacante['id'] = doc.id

    return render(
        request,
        'app_empleate/editar_vacante.html',
        {'vacante': vacante}
    )


def buscar_vacantes(request):
    vacantes = _obtener_vacantes_firestore()

    categoria = request.GET.get('categoria')
    salario_min = request.GET.get('salario_min')
    salario_max = request.GET.get('salario_max')

    if categoria:
        vacantes = [
            v for v in vacantes
            if categoria.lower() in str(v.get('categoria', '')).lower()
        ]

    if salario_min:
        try:
            min_val = float(salario_min)
            vacantes = [
                v for v in vacantes
                if float(v.get('salario', 0)) >= min_val
            ]
        except ValueError:
            pass

    if salario_max:
        try:
            max_val = float(salario_max)
            vacantes = [
                v for v in vacantes
                if float(v.get('salario', 0)) <= max_val
            ]
        except ValueError:
            pass

    return render(
        request,
        'app_empleate/buscar_vacantes.html',
        {'vacantes': vacantes}
    )