from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from biblioteca import views

urlpatterns = [

    # Administracao
    path('admin/', admin.site.urls),

    # Autenticação
    path('login/', auth_views.LoginView.as_view(
        template_name='login.html'
    ), name='login'),

    path('logout/', auth_views.LogoutView.as_view(),
         name='logout'),

    #dashboard
    path('', views.dashboard, name='dashboard'),

    # Livros
    path('livros/', views.listar_livros, name='listar_livros'),
    path('livros/novo/', views.cadastrar_livro, name='cadastrar_livro'),
    path('livros/<int:id>/editar/', views.editar_livro, name='editar_livro'),
    path('livros/<int:id>/excluir/', views.excluir_livro, name='excluir_livro'),

    #categorias
    path('categorias/', views.listar_categorias, name='listar_categorias'),
    path('categorias/nova/', views.cadastrar_categoria, name='cadastrar_categoria'),
    path('categorias/<int:id>/editar/', views.editar_categoria, name='editar_categoria'),
    path('categorias/<int:id>/excluir/', views.excluir_categoria, name='excluir_categoria'),

    #leitor
    path('leitores/', views.listar_leitores, name='listar_leitores'),
    path('leitores/novo/', views.cadastrar_leitor, name='cadastrar_leitor'),
    path('leitores/<int:id>/editar/', views.editar_leitor, name='editar_leitor'),
    path('leitores/<int:id>/excluir/', views.excluir_leitor, name='excluir_leitor'),

    # Relatórios
    path('relatorios/', views.relatorios, name='relatorios'),
    path('relatorios/exportar/', views.exportar_relatorio, name='exportar_relatorio'),
    path('emprestimos/', views.listar_emprestimos, name='listar_emprestimos'),
    path('emprestimos/novo/', views.cadastrar_emprestimo, name='cadastrar_emprestimo'),
    path('emprestimos/<int:id>/devolver/', views.devolver_emprestimo, name='devolver_emprestimo'),
    path('usuarios/', views.listar_usuarios, name='listar_usuarios'),
    path('usuarios/novo/', views.cadastrar_usuario, name='cadastrar_usuario'),
    path('usuarios/<int:id>/editar/', views.editar_usuario, name='editar_usuario'),

    # API REST
    path('api/v1/', include('biblioteca.api_urls')),

    # Autenticação da API
    path('api-auth/', include('rest_framework.urls')),

    path(
    'livros/consultar-isbn/',
    views.consultar_google_books,
    name='consultar_google_books'
    ),
]
