from django.db import models
from django.contrib.auth.models import User

class Perfil(models.Model):
    PAPEL_CHOICES = (
        (1, 'Administrador'),
        (2, 'Bibliotecário'),
        (3, 'Leitor'),
    )

    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    papel = models.PositiveSmallIntegerField(choices=PAPEL_CHOICES, default=3)
    aniversario = models.DateField(null=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.usuario.username} ({self.get_papel_display()})"

class Livro(models.Model):
    titulo = models.CharField(max_length=200)
    autor = models.CharField(max_length=150)
    isbn = models.CharField(max_length=20, unique=True)
    ano_publicacao = models.PositiveIntegerField()
    quantidade_exemplares = models.PositiveIntegerField(default=1)
    disponivel = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.titulo} - {self.autor}"

class Emprestimo(models.Model):
    livro = models.ForeignKey(Livro, on_delete=models.CASCADE)
    leitor = models.ForeignKey(Perfil, on_delete=models.CASCADE)
    data_emprestimo = models.DateField(auto_now_add=True)
    data_devolucao_prevista = models.DateField()
    devolvido = models.BooleanField(default=False)
    STATUS_CHOICES = (
    ('pendente', 'Solicitado (Pendente)'),
    ('aprovado', 'Em Aberto (Aprovado)'),
    ('devolvido', 'Devolvido'),
    ('recusado', 'Recusado'),
)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='aprovado')

    def __str__(self):
        return f"{self.livro.titulo} -> {self.leitor.usuario.username}"