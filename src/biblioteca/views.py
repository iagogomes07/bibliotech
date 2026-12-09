from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Livro, Leitor, Emprestimo
from django.db.models import Q
from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied
from .forms import LivroForm, CategoriaForm, LeitorForm
from django.shortcuts import get_object_or_404
from django.db.models.deletion import ProtectedError
from .models import Categoria



@login_required
def dashboard(request):
    hoje = timezone.localdate()

    context = {
        'total_livros': Livro.objects.count(),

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
    }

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
        request.user.perfil in ['ADMIN', 'BIBLIOTECARIO']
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
        request.user.perfil in ['ADMIN', 'BIBLIOTECARIO']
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
        request.user.perfil in ['ADMIN', 'BIBLIOTECARIO']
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
        request.user.perfil in ['ADMIN', 'BIBLIOTECARIO']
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
        request.user.perfil in ['ADMIN', 'BIBLIOTECARIO']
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
        request.user.perfil in ['ADMIN', 'BIBLIOTECARIO']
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
        request.user.perfil in ['ADMIN', 'BIBLIOTECARIO']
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
        request.user.perfil in ['ADMIN', 'BIBLIOTECARIO']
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
        request.user.perfil in ['ADMIN', 'BIBLIOTECARIO']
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