import csv

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Q, Sum
from django.core.exceptions import PermissionDenied
from django.db.models.deletion import ProtectedError
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_GET

from .models import Livro, Leitor, Emprestimo, Categoria
from .forms import LivroForm, CategoriaForm, LeitorForm
from .permissions import (pode_gerenciar, gerenciamento_required, administrador_required,)
from .services import buscar_livro_google

@login_required
def dashboard(request):

    hoje = timezone.localdate()

    context = {
        'total_livros': Livro.objects.count(),
        'hoje': hoje,
    }

    if pode_gerenciar(request.user):

        context.update({
            'total_leitores': Leitor.objects.count(),

            'emprestimos_ativos': Emprestimo.objects.filter(
                status__in=['ATIVO', 'ATRASADO']
            ).count(),

            'emprestimos_atrasados': Emprestimo.objects.filter(
                status__in=['ATIVO', 'ATRASADO'],
                data_prevista_devolucao__lt=hoje
            ).count(),

            'emprestimos_recentes': Emprestimo.objects.select_related(
                'livro', 'leitor'
            ).order_by('-data_emprestimo', '-id')[:5],
        })

    return render(request, 'dashboard.html', context)

@login_required
def listar_livros(request):
    busca = request.GET.get('busca', '').strip()

    livros = Livro.objects.select_related('categoria').all()

    if busca:
        livros = livros.filter(
            Q(titulo__icontains=busca) |
            Q(autor__icontains=busca) |
            Q(isbn__icontains=busca)
        )

    livros = livros.order_by('titulo')

    context = {
        'livros': livros,
        'busca': busca,
    }

    return render(request, 'livros.html', context)

@login_required
def cadastrar_livro(request):

    if not (
        request.user.is_superuser or
        request.user.perfil in ['ADMINISTRADOR', 'BIBLIOTECARIO']
    ):
        raise PermissionDenied

    if request.method == 'POST':
        form = LivroForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('listar_livros')

    else:
        form = LivroForm()

    return render(request, 'livro_form.html', {
        'form': form,
        'titulo': 'Cadastrar livro',
    })

@login_required
def editar_livro(request, id):

    if not (
        request.user.is_superuser or
        request.user.perfil in ['ADMINISTRADOR', 'BIBLIOTECARIO']
    ):
        raise PermissionDenied

    livro = get_object_or_404(Livro, id=id)

    if request.method == 'POST':
        form = LivroForm(request.POST, instance=livro)

        if form.is_valid():
            form.save()
            return redirect('listar_livros')

    else:
        form = LivroForm(instance=livro)

    return render(request, 'livro_form.html', {
        'form': form,
        'titulo': 'Editar livro',
    })

@login_required
def excluir_livro(request, id):

    if not (
        request.user.is_superuser or
        request.user.perfil in ['ADMINISTRADOR', 'BIBLIOTECARIO']
    ):
        raise PermissionDenied

    livro = get_object_or_404(Livro, id=id)
    erro = None

    if request.method == 'POST':
        try:
            livro.delete()
            return redirect('listar_livros')

        except ProtectedError:
            erro = 'Este livro possui registros de empréstimos e não pode ser excluído.'

    return render(request, 'livro_excluir.html', {
        'livro': livro,
        'erro': erro,
    })

@login_required
def listar_categorias(request):

    busca = request.GET.get('busca', '').strip()

    categorias = Categoria.objects.all()

    if busca:
        categorias = categorias.filter(
            Q(nome__icontains=busca) |
            Q(descricao__icontains=busca)
        )

    categorias = categorias.order_by('nome')

    return render(request, 'categorias.html', {
        'categorias': categorias,
        'busca': busca,
    })

@login_required
def cadastrar_categoria(request):

    if not (
        request.user.is_superuser or
        request.user.perfil in ['ADMINISTRADOR', 'BIBLIOTECARIO']
    ):
        raise PermissionDenied

    if request.method == 'POST':
        form = CategoriaForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('listar_categorias')

    else:
        form = CategoriaForm()

    return render(request, 'categoria_form.html', {
        'form': form,
        'titulo': 'Cadastrar categoria',
    })


@login_required
def editar_categoria(request, id):

    if not (
        request.user.is_superuser or
        request.user.perfil in ['ADMINISTRADOR', 'BIBLIOTECARIO']
    ):
        raise PermissionDenied

    categoria = get_object_or_404(Categoria, id=id)

    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)

        if form.is_valid():
            form.save()
            return redirect('listar_categorias')

    else:
        form = CategoriaForm(instance=categoria)

    return render(request, 'categoria_form.html', {
        'form': form,
        'titulo': 'Editar categoria',
    })


@login_required
def excluir_categoria(request, id):

    if not (
        request.user.is_superuser or
        request.user.perfil in ['ADMINISTRADOR', 'BIBLIOTECARIO']
    ):
        raise PermissionDenied

    categoria = get_object_or_404(Categoria, id=id)
    erro = None

    if request.method == 'POST':

        if Livro.objects.filter(categoria=categoria).exists():
            erro = 'Esta categoria possui livros vinculados e não pode ser excluída.'

        else:
            try:
                categoria.delete()
                return redirect('listar_categorias')

            except ProtectedError:
                erro = 'Não foi possível excluir esta categoria.'

    return render(request, 'categoria_excluir.html', {
        'categoria': categoria,
        'erro': erro,
    })

@login_required
def listar_leitores(request):

    if not (
        request.user.is_superuser or
        request.user.perfil in ['ADMINISTRADOR', 'BIBLIOTECARIO']
    ):
        raise PermissionDenied

    busca = request.GET.get('busca', '').strip()

    leitores = Leitor.objects.all()

    if busca:
        leitores = leitores.filter(
            Q(nome__icontains=busca) |
            Q(cpf__icontains=busca) |
            Q(email__icontains=busca)
        )

    leitores = leitores.order_by('nome')

    return render(request, 'leitores.html', {
        'leitores': leitores,
        'busca': busca,
    })


@login_required
def cadastrar_leitor(request):

    if not (
        request.user.is_superuser or
        request.user.perfil in ['ADMINISTRADOR', 'BIBLIOTECARIO']
    ):
        raise PermissionDenied

    if request.method == 'POST':
        form = LeitorForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('listar_leitores')

    else:
        form = LeitorForm()

    return render(request, 'leitor_form.html', {
        'form': form,
        'titulo': 'Cadastrar leitor',
    })


@login_required
def editar_leitor(request, id):

    if not (
        request.user.is_superuser or
        request.user.perfil in ['ADMINISTRADOR', 'BIBLIOTECARIO']
    ):
        raise PermissionDenied

    leitor = get_object_or_404(Leitor, id=id)

    if request.method == 'POST':
        form = LeitorForm(request.POST, instance=leitor)

        if form.is_valid():
            form.save()
            return redirect('listar_leitores')

    else:
        form = LeitorForm(instance=leitor)

    return render(request, 'leitor_form.html', {
        'form': form,
        'titulo': 'Editar leitor',
    })


@login_required
def excluir_leitor(request, id):

    if not (
        request.user.is_superuser or
        request.user.perfil in ['ADMINISTRADOR', 'BIBLIOTECARIO']
    ):
        raise PermissionDenied

    leitor = get_object_or_404(Leitor, id=id)
    erro = None

    if request.method == 'POST':

        try:
            leitor.delete()
            return redirect('listar_leitores')

        except ProtectedError:
            erro = 'Este leitor possui registros de empréstimos e não pode ser excluído.'

    return render(request, 'leitor_excluir.html', {
        'leitor': leitor,
        'erro': erro,
    })

def obter_emprestimos_relatorio(status):

    hoje = timezone.localdate()

    emprestimos = Emprestimo.objects.select_related(
        'livro', 'leitor'
    ).all()

    if status == 'ATIVO':

        emprestimos = emprestimos.filter(
            status__in=['ATIVO', 'ATRASADO'],
            data_prevista_devolucao__gte=hoje
        )

    elif status == 'ATRASADO':

        emprestimos = emprestimos.filter(
            status__in=['ATIVO', 'ATRASADO'],
            data_prevista_devolucao__lt=hoje
        )

    elif status == 'DEVOLVIDO':

        emprestimos = emprestimos.filter(
            status='DEVOLVIDO'
        )

    return emprestimos.order_by('-data_emprestimo', '-id')


@login_required
@gerenciamento_required
def relatorios(request):

    hoje = timezone.localdate()
    status = request.GET.get('status', '')

    total_exemplares = Livro.objects.aggregate(
        total=Sum('quantidade')
    )['total'] or 0

    total_emprestados = Emprestimo.objects.filter(
        status__in=['ATIVO', 'ATRASADO']
    ).count()

    context = {
        'total_livros': Livro.objects.count(),

        'total_exemplares': total_exemplares,

        'total_disponiveis': total_exemplares - total_emprestados,

        'total_leitores': Leitor.objects.count(),

        'total_emprestimos': Emprestimo.objects.count(),

        'total_ativos': total_emprestados,

        'total_atrasados': Emprestimo.objects.filter(
            status__in=['ATIVO', 'ATRASADO'],
            data_prevista_devolucao__lt=hoje
        ).count(),

        'total_devolvidos': Emprestimo.objects.filter(
            status='DEVOLVIDO'
        ).count(),

        'emprestimos': obter_emprestimos_relatorio(status),

        'status': status,

        'hoje': hoje,
    }

    return render(request, 'relatorios.html', context)

def proteger_celula_csv(valor):

    texto = str(valor)

    if texto.lstrip().startswith(('=', '+', '-', '@')):
        return "'" + texto

    if texto.startswith(('\t', '\r', '\n')):
        return "'" + texto

    return texto

@login_required
@gerenciamento_required
def exportar_relatorio(request):

    status = request.GET.get('status', '')
    hoje = timezone.localdate()

    emprestimos = obter_emprestimos_relatorio(status)

    response = HttpResponse(
        content_type='text/csv; charset=utf-8'
    )

    response['Content-Disposition'] = (
        'attachment; filename="relatorio_bibliotech.csv"'
    )

    response['Cache-Control'] = 'no-store'

    response.write('\ufeff')

    writer = csv.writer(response, delimiter=';')

    writer.writerow([
        'Livro',
        'Leitor',
        'Data do empréstimo',
        'Prazo de devolução',
        'Data da devolução',
        'Status',
    ])

    for emprestimo in emprestimos:

        if emprestimo.status == 'DEVOLVIDO':
            situacao = 'Devolvido'

        elif emprestimo.data_prevista_devolucao < hoje:
            situacao = 'Atrasado'

        else:
            situacao = 'Ativo'

        writer.writerow([
            proteger_celula_csv(emprestimo.livro.titulo),

            proteger_celula_csv(emprestimo.leitor.nome),

            emprestimo.data_emprestimo.strftime('%d/%m/%Y'),

            emprestimo.data_prevista_devolucao.strftime('%d/%m/%Y'),

            emprestimo.data_devolucao.strftime('%d/%m/%Y')
            if emprestimo.data_devolucao else '',

            situacao,
        ])

    return response
from .models import Usuario
from .forms import EmprestimoForm, UsuarioForm, UsuarioEdicaoForm
from django.db import transaction
from django.core.exceptions import ValidationError

@login_required
@gerenciamento_required
def listar_emprestimos(request):
    busca = request.GET.get('busca', '').strip()
    status = request.GET.get('status', '')
    emprestimos = obter_emprestimos_relatorio(status)
    if busca:
        emprestimos = emprestimos.filter(Q(livro__titulo__icontains=busca) | Q(leitor__nome__icontains=busca))
    return render(request, 'emprestimos.html', {'emprestimos': emprestimos, 'busca': busca, 'status': status, 'hoje': timezone.localdate()})

@login_required
@gerenciamento_required
def cadastrar_emprestimo(request):
    form = EmprestimoForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        try:
            with transaction.atomic():
                emprestimo = form.save(commit=False)
                emprestimo.livro = Livro.objects.select_for_update().get(pk=emprestimo.livro_id)
                emprestimo.full_clean()
                emprestimo.save()
            return redirect('listar_emprestimos')
        except ValidationError as erro:
            form.add_error(None, ' '.join(erro.messages))
        except Livro.DoesNotExist:
            form.add_error('livro', 'Livro não encontrado.')
    return render(request, 'emprestimo_form.html', {'form': form, 'titulo': 'Novo empréstimo'})

@login_required
@gerenciamento_required
def devolver_emprestimo(request, id):
    emprestimo = get_object_or_404(Emprestimo, pk=id)
    if request.method == 'POST':
        Emprestimo.objects.filter(pk=id, status__in=['ATIVO', 'ATRASADO']).update(status='DEVOLVIDO', data_devolucao=timezone.localdate())
        return redirect('listar_emprestimos')
    return render(request, 'emprestimo_devolver.html', {'emprestimo': emprestimo})

@login_required
@administrador_required
def listar_usuarios(request):
    busca = request.GET.get('busca', '').strip()
    usuarios = Usuario.objects.order_by('username')
    if busca:
        usuarios = usuarios.filter(Q(username__icontains=busca) | Q(email__icontains=busca) | Q(first_name__icontains=busca) | Q(last_name__icontains=busca))
    return render(request, 'usuarios.html', {'usuarios': usuarios, 'busca': busca})

@login_required
@administrador_required
def cadastrar_usuario(request):
    form = UsuarioForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('listar_usuarios')
    return render(request, 'usuario_form.html', {'form': form, 'titulo': 'Cadastrar usuário'})

@login_required
@administrador_required
def editar_usuario(request, id):
    usuario = get_object_or_404(Usuario, pk=id)
    if (usuario.is_superuser or usuario.is_staff) and not request.user.is_superuser:
        raise PermissionDenied
    form = UsuarioEdicaoForm(request.POST if request.method == 'POST' else None, instance=usuario)
    if request.method == 'POST' and form.is_valid():
        if (usuario.pk == request.user.pk or usuario.is_superuser) and not form.cleaned_data['is_active']:
            form.add_error('is_active', 'Esta conta não pode ser desativada.')
        if usuario.pk == request.user.pk and not request.user.is_superuser and form.cleaned_data['perfil'] != 'ADMINISTRADOR':
            form.add_error('perfil', 'Não é possível remover seu próprio acesso administrativo.')
        if not form.errors:
            form.save()
            return redirect('listar_usuarios')
    return render(request, 'usuario_form.html', {'form': form, 'titulo': 'Editar usuário'})

@login_required
@require_GET
def consultar_google_books(request):

    if not pode_gerenciar(request.user):
        return JsonResponse(
            {'erro': 'Você não possui permissão.'},
            status=403
        )

    isbn = request.GET.get('isbn', '').strip()

    if not isbn:
        return JsonResponse(
            {'erro': 'Informe o ISBN do livro.'},
            status=400
        )

    resultado = buscar_livro_google(isbn)

    if 'erro' in resultado:
        return JsonResponse(resultado, status=400)

    return JsonResponse(resultado)