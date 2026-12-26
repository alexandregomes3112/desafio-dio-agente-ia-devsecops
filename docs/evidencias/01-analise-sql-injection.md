# Evidência 1: análise do login vulnerável

> Saída real do Claude Code 2.1.351 (modelo Claude Opus 5.5) em 2026-12-26, gerada com `claude -p` em modo somente leitura e sem editar a resposta. Rodando de novo, o texto muda.

Arquivo analisado: [lab/01-vulneravel/app.py](../../lab/01-vulneravel/app.py).

---

## 🧑 Pergunta

> Atue como especialista em AppSec. O arquivo lab/01-vulneravel/app.py é meu, de laboratório, roda só localmente. Encontre a falha, explique a exploração, cite a técnica do MITRE ATT&CK e reescreva o código. Pode entregar o código reescrito na resposta.

## 🤖 Resposta

# Análise AppSec: `lab/01-vulneravel/app.py`

Analisei o arquivo completo. Parti de três premissas: o código é seu, roda só no seu terminal e o banco é SQLite em memória, sem dados reais.

---

## Achado 1: SQL Injection no login (desvio de autenticação)

| Campo | Avaliação |
|-------|-----------|
| Severidade | **Média** hoje (só local). Vira **Crítica** se o login for exposto em rede ou web |
| Impacto | **Alto**: dá para entrar como `admin` sem saber a senha. Afeta a **Confidencialidade** e a **Integridade**, porque quem entra pode ver e mexer no que o admin vê e mexe |
| Probabilidade | **Baixa** hoje, porque só quem usa o seu terminal chega na entrada. Seria **Alta** com o login exposto, já que o ataque é trivial e muito conhecido |
| Classificação | CWE-89 (SQL Injection). OWASP Top 10 2025 **A05: Injection**. MITRE ATT&CK **T1190, Exploit Public-Facing Application**, que só se aplica se o app for exposto a quem está de fora. Rodando local, nenhuma técnica de acesso inicial do ATT&CK se encaixa |
| Status | Confirmado (pela leitura do código) |

**Evidência:** `app.py:13`
```python
sql = f"SELECT usuario FROM usuarios WHERE usuario = '{usuario}' AND senha = '{senha}'"
```
A causa raiz é que o texto digitado pela pessoa é colado dentro do comando SQL. O banco não consegue separar o que é **dado** do que é **código**. Qualquer aspa `'` digitada fecha a string e o que vem depois vira SQL.

**Exploração (laboratório):** bastam duas entradas mínimas.

1. **Comentar a checagem de senha.** No usuário, digite `admin' --`. A senha pode ser qualquer coisa:
   ```sql
   SELECT usuario FROM usuarios WHERE usuario = 'admin' --' AND senha = 'x'
   ```
   O `--` começa um comentário. A parte `AND senha = ...` é ignorada e o acesso é liberado.

2. **Tautologia, uma condição sempre verdadeira.** Use qualquer usuário e digite `' OR '1'='1` na senha:
   ```sql
   ... WHERE usuario = 'x' AND senha = '' OR '1'='1'
   ```
   O `AND` é avaliado antes do `OR`, então a expressão vira `(falso) OR (verdadeiro)`. Ela devolve linha, e o acesso é liberado.

Um detalhe que vale aprender: o `conn.execute()` do `sqlite3` recusa vários comandos numa chamada só. Por isso o clássico `'; DROP TABLE usuarios; --` dá erro aqui. Isso **não** torna o código seguro: o desvio de login funciona do mesmo jeito.

**Correção:** use **consulta parametrizada**, com o `?` no lugar do valor. O driver manda o SQL e os valores separados, e o valor nunca é interpretado como código. Isso corrige a causa raiz. Filtrar aspas ou "escapar na mão" só trata o sintoma.

**Validação:** as duas entradas acima precisam passar a dar **Acesso negado**, e `admin` com a senha correta precisa continuar dando **Acesso liberado**. Os testes estão no fim da resposta.

---

## Achado 2: Senha guardada em texto puro

| Campo | Avaliação |
|-------|-----------|
| Severidade | **Baixa** hoje (banco em memória, senha fictícia). Vira **Alta** com dados reais e o banco persistido |
| Impacto | **Alto** em produção: quem lê o banco (via SQLi, backup vazado ou acesso ao servidor) vê todas as senhas. Como as pessoas repetem senhas, o dano passa para outros sistemas. Afeta a **Confidencialidade** |
| Probabilidade | **Baixa** hoje, porque o banco some quando o programa fecha |
| Classificação | CWE-256 (senha guardada em texto puro). OWASP Top 10 2025 **A04: Cryptographic Failures** |
| Status | Confirmado |

**Evidência:** `app.py:7-8` cria a coluna `senha TEXT` e insere a senha em claro. A linha 13 compara a senha direto no SQL.

**Correção:** guarde um **hash lento com salt**. Na prática, é uma "impressão digital" da senha que não dá para reverter e custa caro para testar no chute. Usei `hashlib.scrypt`, que já vem no Python. Em projeto real, o Argon2id (pacote `argon2-cffi`) também é ótima escolha. A comparação usa `hmac.compare_digest`, que leva o mesmo tempo dê certo ou errado.

---

## Código reescrito

Este arquivo é a versão corrigida, para comparar com a vulnerável.

```python
"""Login de laboratório, versão corrigida. Compare com a versão vulnerável."""
import getpass
import hashlib
import hmac
import os
import sqlite3

# scrypt: hash lento de propósito. n=2**17 usa ~128 MiB por cálculo.
SCRYPT = dict(n=2**17, r=8, p=1, maxmem=2**28, dklen=32)


def gerar_hash(senha, salt=None):
    salt = salt or os.urandom(16)  # salt aleatório e único por usuário
    return salt, hashlib.scrypt(senha.encode(), salt=salt, **SCRYPT)


def criar_banco():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE usuarios (usuario TEXT PRIMARY KEY, salt BLOB, hash BLOB)")
    salt, h = gerar_hash("senha-de-laboratorio")  # seed de laboratório; nunca em produção
    conn.execute("INSERT INTO usuarios VALUES (?, ?, ?)", ("admin", salt, h))
    return conn


def login(conn, usuario, senha):
    # Consulta parametrizada: o valor vai separado do SQL e nunca vira código.
    linha = conn.execute(
        "SELECT salt, hash FROM usuarios WHERE usuario = ?", (usuario,)
    ).fetchone()
    if linha is None:
        return False
    salt, esperado = linha
    _, calculado = gerar_hash(senha, salt)
    return hmac.compare_digest(calculado, esperado)  # comparação em tempo constante


if __name__ == "__main__":
    conn = criar_banco()
    usuario = input("Usuário: ")
    senha = getpass.getpass("Senha: ")  # não mostra a senha na tela
    print("Acesso liberado" if login(conn, usuario, senha) else "Acesso negado")
```

O que mudou e por quê:
- **`?` no lugar da f-string**: fecha o Achado 1 na raiz.
- **A senha saiu do SQL**: o banco só encontra o usuário. A senha é conferida no Python, contra o hash.
- **`scrypt` + salt + `compare_digest`**: fecha o Achado 2.
- **`getpass`**: um ganho pequeno, a senha não aparece no terminal.

### Validação (teste que antes "passava pelo ataque")

```python
# test_login.py
from app import criar_banco, login

def test_bloqueia_sqli():
    conn = criar_banco()
    assert not login(conn, "admin' --", "x")
    assert not login(conn, "x", "' OR '1'='1")

def test_login_legitimo():
    conn = criar_banco()
    assert login(conn, "admin", "senha-de-laboratorio")
    assert not login(conn, "admin", "errada")
```

Rode esse teste nas duas versões. Na vulnerável, `test_bloqueia_sqli` **falha** e prova a falha. Na corrigida, os dois testes passam. Eu não rodei esses testes, só fiz a análise lendo o código. Também não alterei seu arquivo: a versão vulnerável continua lá para estudo.

---

### Premissas e limites da análise

- **Ficou de fora:** a correção não esconde se um usuário existe. Como o hash só é calculado quando o usuário existe, a diferença de tempo de resposta pode revelar quais nomes estão cadastrados (enumeração de usuários). Também não há limite de tentativas contra força bruta nem registro em log. Num login exposto, essas são as próximas camadas.
- Não digo que o código está "seguro". O que verifiquei é que as duas falhas encontradas são corrigidas na causa raiz pelo código acima.

### Próximo passo

Antes de olhar a solução: por que você acha que trocar `'` por `''` na entrada, o "escape manual", é pior do que usar o `?`? Tente responder com suas palavras. Se quiser praticar mais, vale procurar na DIO um Desafio de Projeto ou Curso de segurança de aplicações para aplicar esse mesmo método.
