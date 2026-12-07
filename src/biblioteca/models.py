from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.utils import timezone

# usuarios
class Usuario(AbstractUser):

    class Perfil(models.TextChoices):
        ADMINISTRADOR = 'ADMINISTRADOR', 'Administrador'
        BIBLIOTECARIO = 'BIBLIOTECARIO', 'Bibliotecário'
        LEITOR = 'LEITOR', 'Leitor'

    email = models.EmailField(unique=True)

    perfil = models.CharField(
        max_length=20,
        choices=Perfil.choices,
        default=Perfil.LEITOR
    )

    def __str__(self):
        return self.username

# categoria dos livros (um livro pode ter uma categoria, uma categoria pode ter varios livros)
class Categoria(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    descricao = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Categoria'
        verbose_name_plural = 'Categorias'
        ordering = ['nome']

    def __str__(self):
        return self.nome

# livros
class Livro(models.Model):
    titulo = models.CharField(max_length=255)
    autor = models.CharField(max_length=255)
    isbn = models.CharField(max_length=13, unique=True)
    editora = models.CharField(max_length=150, blank=True)
    ano_publicacao = models.PositiveIntegerField()

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='livros'
    )

    quantidade = models.PositiveIntegerField(default=1)

    @property
    def quantidade_emprestada(self):
        return self.emprestimos.filter(
            status__in=['ATIVO', 'ATRASADO']
        ).count()

    @property
    def quantidade_disponivel(self):
        return self.quantidade - self.quantidade_emprestada

    @property
    def disponivel(self):
        return self.quantidade_disponivel > 0

    class Meta:
        verbose_name = 'Livro'
        verbose_name_plural = 'Livros'
        ordering = ['titulo']

    def __str__(self):
        return self.titulo


# leitor, usuario principal
class Leitor(models.Model):
    nome = models.CharField(max_length=150)
    cpf = models.CharField(max_length=11, unique=True)
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=20)
    data_cadastro = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = 'Leitor'
        verbose_name_plural = 'Leitores'
        ordering = ['nome']

    def __str__(self):
        return self.nome

# emprestimo de livro de categoria para leitor
class Emprestimo(models.Model):

    class Status(models.TextChoices):
        ATIVO = 'ATIVO', 'Ativo'
        DEVOLVIDO = 'DEVOLVIDO', 'Devolvido'
        ATRASADO = 'ATRASADO', 'Atrasado'

    livro = models.ForeignKey(
        Livro,
        on_delete=models.PROTECT,
        related_name='emprestimos'
    )

    leitor = models.ForeignKey(
        Leitor,
        on_delete=models.PROTECT,
        related_name='emprestimos'
    )

    data_emprestimo = models.DateField(auto_now_add=True)
    data_prevista_devolucao = models.DateField()
    data_devolucao = models.DateField(null=True, blank=True)

    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.ATIVO
    )

    #impede q emprestre livros sem exemplares
    def clean(self):
        super().clean()

        if self.livro_id and self.status in [
            self.Status.ATIVO,
            self.Status.ATRASADO
        ]:
            emprestimos = Emprestimo.objects.filter(
                livro_id=self.livro_id,
                status__in=['ATIVO', 'ATRASADO']
            ).exclude(pk=self.pk).count()

            if emprestimos >= self.livro.quantidade:
                raise ValidationError({
                    'livro': 'Não existem exemplares disponíveis.'
                })

        if self.data_prevista_devolucao:
            data_inicial = self.data_emprestimo or timezone.localdate()

            if self.data_prevista_devolucao < data_inicial:
                raise ValidationError({
                    'data_prevista_devolucao':
                    'A devolução não pode ser anterior ao empréstimo.'
                })

    # atualiza os livros ao serem devolvidos
    def save(self, *args, **kwargs):

        if self.status == self.Status.DEVOLVIDO:
            if not self.data_devolucao:
                self.data_devolucao = timezone.localdate()
        else:
            self.data_devolucao = None

        super().save(*args, **kwargs)


    @classmethod #define o emprestimo como atrasado
    def atualizar_atrasados(cls):
        return cls.objects.filter(
            status=cls.Status.ATIVO,
            data_prevista_devolucao__lt=timezone.localdate()
        ).update(status=cls.Status.ATRASADO)
  
    class Meta:
        verbose_name = 'Empréstimo'
        verbose_name_plural = 'Empréstimos'
        ordering = ['-data_emprestimo']

    def __str__(self):
        return f'{self.livro} - {self.leitor}'