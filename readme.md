# Sistema de Gestão de Biblioteca

> **Curso:** Técnico Médio Integrado em Informática  
> **Disciplina:** Desenvolvimento de Sistemas para Internet com Framework  
> **Docentes Responsáveis:** Profa. Francenila Rodrigues e Prof. Pedro Artur  
> **Instituição:** Instituto Federal do Sertão Pernambucano – Campus Petrolina  

---

## Integrantes da Equipe
- *Lívia Christina Guimarães de Lira*
- *Clara Amorim Macedo*
- *Ellen Layza Andrade de Souza*
- *Amanda Coelho Santana*
- *Iasmin Amorim da Silva*

---

## Descrição do Sistema
O **Sistema de Gestão de Biblioteca** é uma aplicação web desenvolvida no framework **Django** com o objetivo de automatizar o controle de acervo de obras literárias, a gestão cadastral de usuários por papéis e a operacionalização de empréstimos e devoluções através de interface web completa (Views, Templates e Forms)[cite: 10].

---

## Perfis de Usuário
O sistema adota o modelo nativo de autenticação do Django (`django.contrib.auth.models.User`) acoplado à model customizada `Perfil` por meio de uma relação unívoca (`OneToOneField`). Os papéis e suas atribuições operacionais estão descritos a seguir:

| Papel | Código / Nível | Responsabilidades Operacionais no Sistema |
| :--- | :---: | :--- |
| **Administrador** | `1` | Acesso irrestrito ao Django Admin, gerenciamento global de usuários, definição de papéis e manutenção estrutural do sistema. |
| **Bibliotecário** | `2` | Manutenção cadastral do acervo (inclusão, atualização de exemplares e baixa de livros), registro de saída e baixa na devolução de empréstimos. |
| **Leitor** | `3` | Beneficiário das operações de locação; consulta e busca no acervo, solicitação de empréstimos de obras disponíveis e acompanhamento de prazos e histórico pessoal. |

---

## Regras de Negócio

### 1. Automação de Perfil (*Signals*) e Cadastro Público
- Todo usuário registrado no sistema dispara automaticamente um sinal `post_save` associado à instância de `User`.
- Em background, o sinal cria uma instância correspondente na model `Perfil`, e cadastros realizados pela rota pública (`/registro/`) são atribuídos automaticamente ao papel de **Leitor (`3`)**, assegurando a integridade referencial e o princípio do menor privilégio.

### 2. Gestão de Acervo e Controle Dinâmico de Disponibilidade
- Cada obra possui o registro total de exemplares físicos (`quantidade_exemplares`) e o indicador booleano `disponivel`.
- Ao solicitar ou registrar um empréstimo, o sistema decrementa `1` unidade de `quantidade_exemplares`; ao atingir `0`, `disponivel` é alterado automaticamente para `False` (**Indisponível**).
- A exclusão de um livro remove em cascata os empréstimos a ele vinculados (`on_delete=models.CASCADE`).

### 3. Operações de Empréstimo, Devolução e Segurança
- O empréstimo associa obrigatoriamente um `Livro` a um `Perfil` (relacionamento 1:N), gravando automaticamente `data_emprestimo` e estipulando `data_devolucao_prevista` (prazo padrão de 7 dias nas solicitações online).
- Um leitor não pode solicitar o empréstimo de uma obra que já esteja em sua posse sem devolução pendente (`devolvido=False`).
- Ao registrar a devolução, `devolvido` passa a ser `True`, `1` exemplar é recomposto ao acervo e o livro retorna ao status `disponivel = True` (**Disponível**).
- Todas as views restritas validam a autenticação (`@login_required`) e o papel do usuário (`is_equipe_biblioteca`) no backend antes de executar alterações no banco de dados.

---

## Arquitetura de Dados e Especificação das Models

### 1. Model `Perfil`
Estende o modelo `User` padrão do Django com informações específicas do sistema.

| Campo | Tipo Django | Descrição / Regra |
| :--- | :--- | :--- |
| `usuario` | `OneToOneField(User)` | Chave de associação unívoca com o usuário do Django. |
| `papel` | `PositiveSmallIntegerField` | Choices (`1`: Administrador, `2`: Bibliotecário, `3`: Leitor). |
| `aniversario` | `DateField` | Data de nascimento do titular (`null=True`, `blank=True`). |
| `criado_em` | `DateTimeField` | Timestamp de cadastro do registro (`auto_now_add=True`). |
| `atualizado_em` | `DateTimeField` | Timestamp de alteração cadastral (`auto_now=True`). |

### 2. Model `Livro`
Representa as obras literárias cadastradas no acervo.

| Campo | Tipo Django | Descrição / Regra |
| :--- | :--- | :--- |
| `titulo` | `CharField(max_length=200)` | Nome da obra literária. |
| `autor` | `CharField(max_length=150)` | Autor ou organizador da publicação. |
| `isbn` | `CharField(max_length=20, unique=True)` | Código identificador internacional padronizado. |
| `ano_publicacao` | `PositiveIntegerField` | Ano de lançamento do volume. |
| `quantidade_exemplares` | `PositiveIntegerField(default=1)` | Quantidade total de cópias físicas pertencentes ao acervo. |
| `disponivel` | `BooleanField(default=True)` | Sinalizador de aptidão da obra para novas locações. |

### 3. Model `Emprestimo`
Registra a relação temporal de locação entre livros e leitores.

| Campo | Tipo Django | Descrição / Regra |
| :--- | :--- | :--- |
| `livro` | `ForeignKey(Livro, on_delete=CASCADE)` | Relação 1:N com `Livro` (um livro pode possuir vários empréstimos ao longo do tempo). |
| `leitor` | `ForeignKey(Perfil, on_delete=CASCADE)` | Relação 1:N com `Perfil` do usuário responsável pela retirada. |
| `data_emprestimo` | `DateField(auto_now_add=True)` | Data de registro da retirada física. |
| `data_devolucao_prevista` | `DateField` | Prazo acordado para retorno da obra à biblioteca. |
| `devolvido` | `BooleanField(default=False)` | Controle de status de devolução do empréstimo. |

---

## Views e sua Descrição

| View | Rota | Descrição e Controle de Acesso |
| :--- | :--- | :--- |
| `registro_view` | `/registro/` | Exibe e processa o cadastro público de novos leitores, realizando login automático após a criação da conta. |
| `login_view` | `/login/` | Valida as credenciais do usuário e inicia a sessão autenticada no sistema. |
| `logout_view` | `/logout/` | Encerra a sessão ativa e redireciona para a tela de login. |
| `lista_livros` | `/` | Exibe o catálogo de livros para usuários logados (`@login_required`), permitindo busca por título ou autor (`?q=`). |
| `criar_livro` | `/livros/novo/` | Restrita a Administradores e Bibliotecários; processa o cadastro de novas obras no acervo. |
| `editar_livro` | `/livros/<pk>/editar/` | Restrita a Administradores e Bibliotecários; permite atualizar os dados e o estoque de um livro existente. |
| `excluir_livro` | `/livros/<pk>/excluir/` | Restrita a Administradores e Bibliotecários; exibe confirmação e remove o registro do banco. |
| `lista_emprestimos` | `/emprestimos/` | Lista todos os empréstimos para a equipe da biblioteca e filtra apenas os empréstimos do próprio usuário quando acessada por um Leitor. |
| `solicitar_emprestimo` | `/livros/<livro_pk>/solicitar/` | Permite que o Leitor solicite um exemplar disponível pelo catálogo, abatendo o estoque e definindo devolução em 7 dias. |
| `criar_emprestimo` | `/emprestimos/novo/` | Restrita a Administradores e Bibliotecários; registra manualmente um empréstimo selecionando livro e leitor. |
| `devolver_emprestimo` | `/emprestimos/<pk>/devolver/` | Restrita a Administradores e Bibliotecários; finaliza o empréstimo (`devolvido=True`) e repõe o exemplar ao estoque. |

---

## Forms e sua Descrição

| Formulário | Classe Base | Onde e Para que é Usado |
| :--- | :--- | :--- |
| `RegistroUsuarioForm` | `UserCreationForm` | Usado em `/registro/` para cadastrar um novo `User` (nome, sobrenome, e-mail, senha) e preencher `aniversario` e `papel = 3` (Leitor) no `Perfil` criado pelo signal. |
| `LoginForm` | `AuthenticationForm` | Usado em `/login/` para validar usuário e senha na autenticação. |
| `LivroForm` | `ModelForm` (`Livro`) | Usado em `/livros/novo/` (novo registro) e `/livros/<pk>/editar/` (edição) para validar e salvar os dados das obras. |
| `EmprestimoForm` | `ModelForm` (`Emprestimo`) | Usado em `/emprestimos/novo/` para registrar empréstimos; sobrescreve `__init__` para filtrar apenas livros com `disponivel=True` e `quantidade_exemplares > 0`, além de usuários com `papel=3` (Leitor). |

---

## Instruções para Executar o Projeto

1. **Clonar o repositório e acessar a pasta do projeto:**
   ```bash
   git clone <URL_DO_REPOSITORIO>
   cd sistema-biblioteca