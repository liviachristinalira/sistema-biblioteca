from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Livro, Emprestimo, Perfil


class RegistroUsuarioForm(UserCreationForm):
    email = forms.EmailField(required=True, label="E-mail")
    first_name = forms.CharField(max_length=100, required=True, label="Nome")
    last_name = forms.CharField(max_length=100, required=True, label="Sobrenome")
    aniversario = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="Data de Nascimento"
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            # Atualiza o Perfil criado automaticamente pelo signal post_save
            perfil = user.perfil
            perfil.aniversario = self.cleaned_data.get('aniversario')
            perfil.papel = 3  # Padrão: Leitor
            perfil.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(label="Usuário")
    password = forms.CharField(widget=forms.PasswordInput, label="Senha")


class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = ['titulo', 'autor', 'isbn', 'ano_publicacao', 'quantidade_exemplares', 'disponivel']
        labels = {
            'titulo': 'Título da Obra',
            'autor': 'Autor(a)',
            'isbn': 'ISBN',
            'ano_publicacao': 'Ano de Publicação',
            'quantidade_exemplares': 'Quantidade de Exemplares',
            'disponivel': 'Disponível para Empréstimo',
        }


class EmprestimoForm(forms.ModelForm):
    class Meta:
        model = Emprestimo
        fields = ['livro', 'leitor', 'data_devolucao_prevista']
        widgets = {
            'data_devolucao_prevista': forms.DateInput(attrs={'type': 'date'}),
        }
        labels = {
            'livro': 'Livro',
            'leitor': 'Leitor',
            'data_devolucao_prevista': 'Data Prevista de Devolução',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['livro'].queryset = Livro.objects.filter(disponivel=True, quantidade_exemplares__gt=0)
        self.fields['leitor'].queryset = Perfil.objects.filter(papel=3)