from django.urls import path, include
from rest_framework.routers import DefaultRouter

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

from .api_views import (
    CategoriaViewSet,
    LivroViewSet,
    LeitorViewSet,
    EmprestimoViewSet,
)


router = DefaultRouter()

router.register(
    'categorias',
    CategoriaViewSet,
    basename='categoria-api'
)

router.register(
    'livros',
    LivroViewSet,
    basename='livro-api'
)

router.register(
    'leitores',
    LeitorViewSet,
    basename='leitor-api'
)

router.register(
    'emprestimos',
    EmprestimoViewSet,
    basename='emprestimo-api'
)


urlpatterns = [
    path('', include(router.urls)),

    path(
        'schema/',
        SpectacularAPIView.as_view(),
        name='schema'
    ),

    path(
        'docs/',
        SpectacularSwaggerView.as_view(
            url_name='schema'
        ),
        name='swagger-ui'
    ),

    path(
        'redoc/',
        SpectacularRedocView.as_view(
            url_name='schema'
        ),
        name='redoc'
    ),
]