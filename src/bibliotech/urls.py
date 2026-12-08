from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from biblioteca import views

urlpatterns = [
    path('admin/', admin.site.urls),

    path('login/', auth_views.LoginView.as_view(
        template_name='login.html'
    ), name='login'),

    path('logout/', auth_views.LogoutView.as_view(),
         name='logout'),

    path('', views.dashboard, name='dashboard'),

    path('livros/', views.listar_livros, name='listar_livros'),

    path('livros/novo/', views.cadastrar_livro, name='cadastrar_livro'),
]