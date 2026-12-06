from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Livro, Emprestimo
from .forms import RegistroUsuarioForm, LoginForm, LivroForm, EmprestimoForm
from datetime import date, timedelta


def is_equipe_biblioteca(user):
    """Retorna True se o usuário for Administrador (1) ou Bibliotecário (2)."""
    return user.is_authenticated and hasattr(user, 'perfil') and user.perfil.papel in [1, 2]


# --- AUTENTICAÇÃO (LOGIN E REGISTRO) ---

def registro_view(request):
    if request.user.is_authenticated:
        return redirect('lista_livros')
    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Cadastro realizado com sucesso!')
            return redirect('lista_livros')
    else:
        form = RegistroUsuarioForm()
    return render(request, 'biblioteca/registro.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('lista_livros')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('lista_livros')
    else:
        form = LoginForm()
    return render(request, 'biblioteca/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


# --- CRUD DE LIVROS ---

@login_required
def lista_livros(request):
    busca = request.GET.get('q', '')
    livros = Livro.objects.all()
    if busca:
        livros = livros.filter(titulo__icontains=busca) | livros.filter(autor__icontains=busca)
    return render(request, 'biblioteca/lista_livros.html', {
        'livros': livros,
        'pode_editar': is_equipe_biblioteca(request.user),
    })


@login_required
def criar_livro(request):
    if not is_equipe_biblioteca(request.user):
        messages.error(request, 'Acesso restrito a Administradores e Bibliotecários.')
        return redirect('lista_livros')

    if request.method == 'POST':
        form = LivroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Livro cadastrado com sucesso!')
            return redirect('lista_livros')
    else:
        form = LivroForm()
    return render(request, 'biblioteca/form_livro.html', {'form': form, 'titulo_pagina': 'Cadastrar Novo Livro'})


@login_required
def editar_livro(request, pk):
    if not is_equipe_biblioteca(request.user):
        messages.error(request, 'Acesso restrito a Administradores e Bibliotecários.')
        return redirect('lista_livros')

    livro = get_object_or_404(Livro, pk=pk)
    if request.method == 'POST':
        form = LivroForm(request.POST, instance=livro)
        if form.is_valid():
            form.save()
            messages.success(request, 'Livro atualizado com sucesso!')
            return redirect('lista_livros')
    else:
        form = LivroForm(instance=livro)
    return render(request, 'biblioteca/form_livro.html', {'form': form, 'titulo_pagina': f'Editar: {livro.titulo}'})


@login_required
def excluir_livro(request, pk):
    if not is_equipe_biblioteca(request.user):
        messages.error(request, 'Acesso restrito.')
        return redirect('lista_livros')

    livro = get_object_or_404(Livro, pk=pk)
    if request.method == 'POST':
        livro.delete()
        messages.success(request, 'Livro excluído do acervo.')
        return redirect('lista_livros')
    return render(request, 'biblioteca/confirmar_exclusao.html', {'objeto': livro})


# --- FLUXO DE EMPRÉSTIMOS ---

@login_required
def lista_emprestimos(request):
    if is_equipe_biblioteca(request.user):
        emprestimos = Emprestimo.objects.select_related('livro', 'leitor__usuario').all()
    else:
        # Leitor visualiza apenas os próprios empréstimos
        emprestimos = Emprestimo.objects.filter(leitor=request.user.perfil)

    return render(request, 'biblioteca/lista_emprestimos.html', {
        'emprestimos': emprestimos,
        'pode_gerenciar': is_equipe_biblioteca(request.user),
    })


@login_required
def criar_emprestimo(request):
    if not is_equipe_biblioteca(request.user):
        messages.error(request, 'Apenas Administradores e Bibliotecários podem registrar empréstimos.')
        return redirect('lista_emprestimos')

    if request.method == 'POST':
        form = EmprestimoForm(request.POST)
        if form.is_valid():
            emprestimo = form.save()
            livro = emprestimo.livro
            if livro.quantidade_exemplares > 0:
                livro.quantidade_exemplares -= 1
                if livro.quantidade_exemplares == 0:
                    livro.disponivel = False
                livro.save()
            messages.success(request, 'Empréstimo registrado!')
            return redirect('lista_emprestimos')
    else:
        form = EmprestimoForm()
    return render(request, 'biblioteca/form_emprestimo.html', {'form': form})


@login_required
def devolver_emprestimo(request, pk):
    if not is_equipe_biblioteca(request.user):
        messages.error(request, 'Acesso restrito.')
        return redirect('lista_emprestimos')

    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    if not emprestimo.devolvido:
        emprestimo.devolvido = True
        emprestimo.save()
        livro = emprestimo.livro
        livro.quantidade_exemplares += 1
        livro.disponivel = True
        livro.save()
        messages.success(request, 'Devolução registrada com sucesso!')
    return redirect('lista_emprestimos')

@login_required
def solicitar_emprestimo(request, livro_pk):
    livro = get_object_or_404(Livro, pk=livro_pk)

    if not livro.disponivel or livro.quantidade_exemplares < 1:
        messages.error(request, 'Este livro não está disponível no momento.')
        return redirect('lista_livros')

    # Evita que o leitor pegue 2 cópias do mesmo livro ao mesmo tempo
    ja_emprestado = Emprestimo.objects.filter(
        livro=livro,
        leitor=request.user.perfil,
        devolvido=False
    ).exists()

    if ja_emprestado:
        messages.warning(request, 'Você já possui um empréstimo ativo deste livro.')
        return redirect('lista_livros')

    Emprestimo.objects.create(
        livro=livro,
        leitor=request.user.perfil,
        data_devolucao_prevista=date.today() + timedelta(days=7),
        devolvido=False
    )

    livro.quantidade_exemplares -= 1
    if livro.quantidade_exemplares == 0:
        livro.disponivel = False
    livro.save()

    messages.success(request, f'Empréstimo de "{livro.titulo}" realizado com sucesso! Prazo: 7 dias.')
    return redirect('lista_emprestimos')