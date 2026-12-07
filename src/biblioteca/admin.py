from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Usuario, Categoria, Livro, Leitor, Emprestimo


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Perfil BiblioTech', {'fields': ('perfil',)}),
    )
    list_display = ('username', 'email', 'perfil', 'is_staff')


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nome')
    search_fields = ('nome',)


@admin.register(Livro)
class LivroAdmin(admin.ModelAdmin):
    search_fields = ('titulo', 'autor', 'isbn')
    list_filter = ('categoria',)
    list_display = (
        'titulo',
        'autor',
        'isbn',
        'categoria',
        'quantidade',
        'quantidade_emprestada',
        'quantidade_disponivel',
        'disponivel'
    )
    


@admin.register(Leitor)
class LeitorAdmin(admin.ModelAdmin):
    list_display = ('nome', 'cpf', 'email', 'telefone')
    search_fields = ('nome', 'cpf', 'email')


@admin.register(Emprestimo)
class EmprestimoAdmin(admin.ModelAdmin):
    list_display = (
        'livro',
        'leitor',
        'data_emprestimo',
        'data_prevista_devolucao',
        'status'
    )
    list_filter = ('status',)
    search_fields = ('livro__titulo', 'leitor__nome')

    #att como atrasado
    def changelist_view(self, request, extra_context=None):
        Emprestimo.atualizar_atrasados()

        return super().changelist_view(
            request, extra_context=extra_context
        )


admin.site.site_header = 'BiblioTech - Administração'
admin.site.site_title = 'BiblioTech'
admin.site.index_title = 'Painel Administrativo'