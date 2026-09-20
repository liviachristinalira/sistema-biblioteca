from django.contrib import admin
from .models import Perfil, Livro, Emprestimo

@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'papel', 'aniversario', 'criado_em')
    list_filter = ('papel',)
    search_fields = ('usuario__username', 'usuario__email')

@admin.register(Livro)
class LivroAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'autor', 'isbn', 'ano_publicacao', 'quantidade_exemplares', 'disponivel')
    list_filter = ('disponivel', 'ano_publicacao')
    search_fields = ('titulo', 'autor', 'isbn')

@admin.register(Emprestimo)
class EmprestimoAdmin(admin.ModelAdmin):
    list_display = ('livro', 'leitor', 'data_emprestimo', 'data_devolucao_prevista', 'devolvido')
    list_filter = ('devolvido', 'data_emprestimo')
    search_fields = ('livro__titulo', 'leitor__usuario__username')