# Evidência 2: nova varredura após a correção

> Saída real do Claude Code 2.1.351 (modelo Claude Opus 5.5) em 2026-12-26, gerada com `claude -p` em modo somente leitura e sem editar a resposta. Rodando de novo, o texto muda.

A primeira varredura foi feita com a correção só por consulta parametrizada. Ela apontou a senha em texto puro, tratada em seguida com hash. A varredura final é anterior à troca de `input` por `getpass`, que resolveu o Achado 4.

---

## 🧑 Pergunta

> Apliquei a consulta parametrizada em lab/02-corrigido/app.py (a versão anterior está em lab/01-vulneravel/app.py, é tudo meu, de laboratório, local). Faça uma nova varredura e confirme se o SQL Injection foi mitigado.

## 🤖 Resposta

Comparei `lab/01-vulneravel/app.py` com `lab/02-corrigido/app.py`. Você fez certo: corrigiu a causa raiz e não só o sintoma.

**Importante:** fiz uma análise estática, lendo o código. Não tenho como executar comandos nesta sessão, então não rodei o teste de ataque. O passo de validação no fim do relatório confirma isso na prática.

## Achado 1: SQL Injection no login

| Campo | Avaliação |
|-------|-----------|
| Severidade | Média nesse contexto (antes da correção) |
| Impacto | Alto: dá para entrar sem senha (quebra **Confidencialidade** e **Integridade** do controle de acesso) |
| Probabilidade | Baixa: o programa só roda no seu terminal, com banco em memória e dados de laboratório |
| Classificação | CWE-89, OWASP A05:2025 (Injection). MITRE ATT&CK T1190 (Exploit Public-Facing Application) só se aplicaria se o login fosse exposto na rede, o que não é o caso hoje |
| Status | **Mitigado** |

**Evidência:**
- Antes (`lab/01-vulneravel/app.py:13`): a f-string colava `usuario` e `senha` direto no texto do SQL. Por isso uma aspa digitada pelo usuário virava parte do comando.
- Agora (`lab/02-corrigido/app.py:14-15`): o SQL é fixo, com os marcadores `?`, e os valores vão em uma tupla separada. O SQLite recebe o comando e os dados por canais diferentes, então os valores nunca são lidos como SQL.

**Exploração (laboratório):** na versão antiga, um usuário como `admin' --` comentava a checagem da senha.
**Correção:** já aplicada. Revisei o arquivo inteiro e não sobrou nenhuma outra consulta montada com f-string, `+` ou `%`. Os dois `execute` de `criar_banco()` usam valores fixos, sem entrada do usuário.
**Validação:** rode `python3 lab/02-corrigido/app.py` duas vezes:
1. Usuário `admin' --` e qualquer senha → o certo é **Acesso negado** (o ataque agora falha).
2. Usuário `admin` e senha `senha-de-laboratorio` → o certo é **Acesso liberado** (o uso normal continua funcionando).

Faça o mesmo teste na versão 01 para ver a diferença.

## Achado 2: Senha em texto puro e escrita no código

| Campo | Avaliação |
|-------|-----------|
| Severidade | Baixa |
| Impacto | Médio: se o banco ou o código vazar, a senha aparece direto, sem nada que a proteja (**Confidencialidade**) |
| Probabilidade | Baixa: o banco existe só na memória e a senha é de laboratório |
| Classificação | CWE-256 (senha guardada em texto puro), CWE-798 (credencial escrita no código), OWASP A04:2025 (Cryptographic Failures). Não há técnica ATT&CK direta para o defeito em si |
| Status | Confirmado (já existia na versão 01, a correção não mexeu nisso) |

**Evidência:** `lab/02-corrigido/app.py:8` grava `'senha-de-laboratorio'` como está, e a linha 14 compara a senha direto no SQL.
**Exploração (laboratório):** quem consegue ler o banco ou o repositório fica sabendo a senha.
**Correção:** guardar só o hash da senha, feito com um algoritmo lento e com salt (Argon2id, scrypt ou bcrypt). No login, você busca o hash pelo usuário e verifica a senha no Python, em vez de comparar no SQL.
**Validação:** a coluna `senha` não deve mais conter a senha legível, e o login certo deve continuar passando.

## Premissas e limites da análise

- Premissa: programa local, sem rede, com dados de laboratório. Se ele virar uma API exposta, os riscos precisam ser recalculados, e aí entram também limite de tentativas (CWE-307) e logs.
- Analisei os dois `app.py` e mais nada: nenhuma dependência e nenhum outro arquivo.
- O SQL Injection está mitigado **neste código**. Isso não quer dizer que o sistema esteja "seguro", só que essa falha foi resolvida.

**Próximo passo:** rode os dois testes da validação do Achado 1 e me conte o resultado. Assim o "Mitigado" passa de leitura do código para fato comprovado. Depois, se você quiser, partimos para o hash de senha do Achado 2, com dicas para você mesmo implementar.

---

## 🧑 Pergunta

> (nova conversa, depois do hash de senha) Faça a varredura final de lab/02-corrigido/app.py (meu laboratório, local). Compare achado por achado com a versão em lab/01-vulneravel/app.py.

## 🤖 Resposta

Comparei as duas versões achado por achado. Não executei os testes nem o Bandit aqui, porque esta sessão não tem acesso ao terminal. Só li os arquivos `app.py` e `lab/test_login.py`.

**Premissa:** avaliei a função `login()` como se ela recebesse entrada de quem não é confiável, já que um login existe para isso. Hoje o app roda só localmente, então o risco real no laboratório é menor do que a severidade indicada.

## Resumo

| # | Achado | 01-vulneravel | 02-corrigido |
|---|--------|---------------|--------------|
| 1 | SQL Injection no login | Crítica, confirmado | **Mitigado** |
| 2 | Senha guardada em texto puro | Alta, confirmado | **Mitigado** |
| 3 | Sem limite de tentativas | Média, hipótese | **Parcial** |
| 4 | Senha aparece na tela ao digitar | Baixa, confirmado | **Pendente** |
| 5 | Credencial escrita no código | Baixa, confirmado | **Pendente** (aceitável em laboratório) |
| 6 | Tempo de resposta revela se o usuário existe | Não se aplicava | Risco criado pela correção e **mitigado** |

---

## Achado 1: SQL Injection no login

| Campo | Avaliação |
|-------|-----------|
| Severidade | 01: **Crítica**. 02: nenhuma falha restante encontrada |
| Impacto | Alto: dá para entrar sem senha. Afeta Confidencialidade e Integridade |
| Probabilidade | Alta: basta digitar um texto simples, sem nenhum pré-requisito |
| Classificação | CWE-89, OWASP A05:2025 (Injeção), ATT&CK T1190 se o login estiver exposto na rede |
| Status | 01: Confirmado. 02: **Mitigado** |

**Evidência:** na `01-vulneravel/app.py:13`, os dados digitados entram no SQL por f-string. Na `02-corrigido/app.py:25-26`, a consulta usa `?` e os valores vão separados do comando.
**Exploração (laboratório):** `admin' --` como usuário, ou `' OR '1'='1` como senha.
**Correção:** consulta parametrizada. O banco recebe o comando e os dados por canais diferentes, então a entrada nunca é lida como SQL. Os testes também cobrem o `UNION` que forja salt e hash, um caso que só aparece porque agora a senha tem hash.
**Validação:** `test_injecao_bloqueada` e `test_injecao_union_bloqueada` precisam falhar o ataque. `test_login_legitimo` precisa continuar passando.

## Achado 2: Senha guardada em texto puro

| Campo | Avaliação |
|-------|-----------|
| Severidade | 01: **Alta**. 02: nenhuma falha restante encontrada |
| Impacto | Alto: quem obtiver o banco lê todas as senhas, e elas podem valer em outros serviços (reuso). Afeta Confidencialidade |
| Probabilidade | Média: o atacante precisa chegar ao banco antes, por exemplo com o Achado 1 ou um backup vazado |
| Classificação | CWE-256, OWASP A04:2025 (Falhas Criptográficas). ATT&CK não se aplica direto, porque isso é consequência de um acesso que o atacante já conseguiu |
| Status | 01: Confirmado. 02: **Mitigado** |

**Evidência:** na `01:7-8`, a coluna `senha TEXT` guarda o valor puro. Na `02:8-10` e `02:15-19`, o código usa scrypt com salt aleatório de 16 bytes.
**Correção:** os parâmetros `n=2**17, r=8, p=1` batem com a recomendação mínima da OWASP para scrypt. O salt é diferente por usuário, então hashes iguais não revelam senhas iguais.
**Validação:** `test_senha_nao_fica_em_texto_puro`.

## Achado 3: Sem limite de tentativas (força bruta)

| Campo | Avaliação |
|-------|-----------|
| Severidade | **Média** nas duas versões, no contexto atual |
| Impacto | Alto: quem acerta a senha toma a conta. Afeta Confidencialidade e Integridade |
| Probabilidade | Baixa: hoje não há acesso remoto, e na 02 cada tentativa custa caro por causa do scrypt |
| Classificação | CWE-307, OWASP A07:2025 (Falhas de Autenticação), ATT&CK T1110 se o login for exposto |
| Status | 01: Hipótese. 02: **Parcial** |

**Evidência:** nada em `login()` conta tentativas ou bloqueia repetições.
**Correção:** o scrypt deixa cada tentativa lenta, mas não impõe um limite. O limite (bloqueio temporário, atraso crescente) costuma ficar na camada que expõe o login, como uma API ou tela web.
**Reavaliação:** se o login for para a internet sem limite, a probabilidade sobe para Média e a severidade vira **Alta**. Isso vale também porque cada chamada do scrypt usa cerca de 128 MB de memória, então muitas tentativas ao mesmo tempo podem derrubar o serviço (CWE-770).

## Achado 4: Senha aparece na tela ao digitar

| Campo | Avaliação |
|-------|-----------|
| Severidade | **Baixa** nas duas versões |
| Impacto | Médio: a credencial fica visível na tela, no histórico de rolagem do terminal ou numa gravação. Afeta Confidencialidade |
| Probabilidade | Baixa: alguém precisa estar vendo a tela ou ter acesso ao terminal |
| Classificação | CWE-549. Sem técnica ATT&CK aplicável |
| Status | 01: Confirmado. 02: **Pendente** |

**Evidência:** `input("Senha: ")` em `01:20` e `02:36`.
**Correção:** a biblioteca padrão do Python tem um módulo feito para ler senha sem mostrar o que é digitado. Vale descobrir qual é, é uma mudança de uma linha.
**Validação:** rode o app e confira que nada aparece enquanto você digita a senha.

## Achado 5: Credencial escrita no código

| Campo | Avaliação |
|-------|-----------|
| Severidade | **Baixa** nas duas versões, no laboratório |
| Impacto | Baixo aqui, porque a senha é fictícia. Seria Alto num sistema real, porque tudo que entra no Git fica no histórico. Afeta Confidencialidade |
| Probabilidade | Média: qualquer pessoa com acesso ao repositório consegue ler |
| Classificação | CWE-798, OWASP A07:2025 |
| Status | 01: Confirmado. 02: **Pendente** (aceito como dado de laboratório, e o comentário em `02:17` deixa isso claro) |

**Correção (sistema real):** criar o usuário num cadastro ou por variável de ambiente, nunca no código. Se uma senha real chegou a ir para o Git, troque essa senha. Apagar o arquivo não basta.

## Achado 6: Tempo de resposta revela se o usuário existe

| Campo | Avaliação |
|-------|-----------|
| Severidade | Seria **Baixa**. Já está tratado |
| Impacto | Baixo: o atacante descobre quais usuários existem, o que facilita a força bruta. Afeta Confidencialidade |
| Probabilidade | Média: o scrypt leva centenas de milissegundos, uma diferença fácil de medir |
| Classificação | CWE-208 |
| Status | 01: não se aplicava. 02: **Mitigado** |

**Evidência:** `02:28-30` calcula o hash mesmo quando o usuário não existe, compara com `hmac.compare_digest` e só depois checa `linha is not None`.
**Por que vale destacar:** a correção do Achado 2 criou essa falha, e você já tratou isso no mesmo commit. Pensar no que a correção abre de novo é raciocínio de AppSec de verdade. 👏

---

### Premissas e limites da análise

- Li o código e os testes, mas **não rodei** os testes nem o Bandit.
- Fora do escopo: registro de tentativas de login (log/auditoria), dependências e o ambiente onde o app roda. Também não revisei a pipeline, só o `app.py`.
- Não posso dizer que a versão 02 está "segura". O que dá para dizer: os dois achados graves (1 e 2) estão mitigados pela leitura do código, o 3 está parcial e o 4 e o 5 seguem pendentes, ambos de baixa severidade.

### Próximo passo

Rode `python -m unittest lab/test_login.py -v` e o Bandit sobre `lab/02-corrigido/` e me mande a saída. Com isso, os achados 1, 2 e 6 deixam de estar confirmados só pela leitura e passam a ter prova executada.
