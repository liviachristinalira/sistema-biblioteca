# Sistema de Gestão de Biblioteca

> **Curso:** Técnico Médio Integrado em Informática  
> **Disciplina:** Desenvolvimento de Sistemas para Internet com Framework  
> **Docentes Responsáveis:** Profa. Francenila Rodrigues e Prof. Pedro Artur  
> **Instituição:** Instituto Federal do Sertão Pernambucano – Campus Petrolina  
>  

---

## Integrantes da Equipe
  - *Lívia Christina Guimarães de Lira*
  - *Clara Amorim Macedo*
  - *Ellen Layza Andrade de Souza*
  - *Amanda Coelho Santana*
  - *Iasmin Amorim da Silva*

---

## Descrição do Sistema
O **Sistema de Gestão de Biblioteca** é uma aplicação web desenvolvida no framework **Django** com o objetivo de automatizar o controle de acervo de obras literárias, a gestão cadastral de usuários por papéis e a operacionalização de empréstimos e devoluções.

## Perfis de Usuário
O sistema adota o modelo nativo de autenticação do Django (`django.contrib.auth.models.User`) acoplado à model customizada `Perfil` por meio de uma relação unívoca (`OneToOneField`). Os papéis e suas atribuições operacionais estão descritos a seguir:

| Papel | Código / Nível | Responsabilidades Operacionais no Sistema |
| :--- | :---: | :--- |
| **Administrador** | `1` | Acesso irrestrito ao Django Admin, gerenciamento global de usuários, definição de papéis e manutenção estrutural do sistema. |
| **Bibliotecário** | `2` | Manutenção cadastral do acervo (inclusão, atualização de exemplares e baixa de livros), registro de saída e baixa na devolução de empréstimos. |
| **Leitor** | `3` | Beneficiário das operações de locação; consulta de disponibilidade do acervo, acompanhamento de prazos de entrega e histórico pessoal. |

---

## Regras de Negócio

### 1. Automação de Perfil (*Signals*)
- Todo usuário registrado no sistema dispara automaticamente um sinal `post_save` associado à instância de `User`.
- Em background, o sinal cria uma instância correspondente na model `Perfil` com o papel padrão configurado, assegurando a integridade referencial.

### 2. Gestão de Acervo e Disponibilidade
- Cada obra possui o registro total de exemplares físicos (`quantidade_exemplares`).
- O atributo booleano `disponivel` é a chave indicadora da aptidão da obra para novos empréstimos.
- A exclusão de um livro remove em cascata os empréstimos a ele vinculados (`on_delete=models.CASCADE`).

### 3. Operações de Empréstimo e Devolução
- O empréstimo associa obrigatoriamente um `Livro` a um `Perfil` (relacionamento 1:N).
- A data da retirada (`data_emprestimo`) é gravada automaticamente no momento do cadastro.
- A data limite de retorno é estipulada em `data_devolucao_prevista`.
- O encerramento do empréstimo é sinalizado pelo campo booleano `devolvido` (padrão `False`).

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

