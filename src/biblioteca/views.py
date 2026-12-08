from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Livro, Leitor, Emprestimo
from django.db.models import Q
from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied
from .forms import LivroForm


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
        request.user.perfil in ['ADMIN', 'BIBLIOTECARIO']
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