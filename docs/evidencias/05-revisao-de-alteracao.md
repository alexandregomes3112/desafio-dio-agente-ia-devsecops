# Evidência 5: revisão de alteração antes do merge (DevSecOps)

> Saída real do Claude Code 2.1.351 (modelo Claude Opus 5.5) em 2026-12-26, gerada com `claude -p` em modo somente leitura e sem editar a resposta. Rodando de novo, o texto muda.

Alteração revisada: [lab/exemplos/alteracao-insegura.diff](../../lab/exemplos/alteracao-insegura.diff). Nesta revisão o agente apontou que os testes da época não pegavam a regressão. O teste `test_injecao_union_bloqueada` foi criado a partir disso.

O hash `cd287d8` citado na resposta é anterior à reescrita do autor dos commits. Ele corresponde ao commit `fix(lab): corrige SQL Injection com consulta parametrizada`.

---

## 🧑 Pergunta

> Antes do merge, revise a alteração em lab/exemplos/alteracao-insegura.diff (é do meu laboratório local). O autor diz que só 'simplificou a consulta'.

## 🤖 Resposta

Essa mudança faz mais do que "simplificar a consulta": ela traz de volta a SQL Injection que o commit `cd287d8` tinha corrigido. Pior: os testes atuais continuam passando com ela.

## Achado 1: SQL Injection reintroduzida no login

| Campo | Avaliação |
|-------|-----------|
| Severidade | **Alta** (Impacto Alto × Probabilidade Média, pela matriz) |
| Impacto | Alto: dá para entrar sem saber a senha (quebra **Confidencialidade** e **Integridade**). Uma entrada malformada também derruba a função com exceção (**Disponibilidade**). |
| Probabilidade | Média: o `usuario` é digitado direto por quem usa o programa, sem nenhum filtro. Fica em Média só porque hoje o programa roda local, com `input()`. Se virar uma API exposta na internet, sobe para Alta e a severidade vira **Crítica**. |
| Classificação | CWE-89 (SQL Injection), OWASP Top 10 2025 A05 (Injeção). MITRE ATT&CK T1190 (*Exploit Public-Facing Application*), que só se aplica se o login ficar exposto na rede. |
| Status | Confirmado (pela leitura do código) |

**Evidência:** `lab/exemplos/alteracao-insegura.diff:9`

```python
linha = conn.execute(f"SELECT salt, hash FROM usuarios WHERE usuario = '{usuario}'").fetchone()
```

O texto digitado passa a fazer parte do comando SQL. Com o `?`, o banco recebia o valor separado do comando e nunca o executava como código. É a mesma causa raiz da versão `01-vulneravel/app.py:13`.

**Exploração (laboratório):** a parte mais interessante dessa análise é esta. Os ataques que estão nos testes (`admin' --` e `' OR '1'='1`) **não funcionam mais** nessa versão. A consulta devolve a linha do admin, mas a senha ainda é conferida com scrypt e `compare_digest`. Só que existe outro caminho: com um `UNION SELECT`, quem ataca faz a consulta devolver **um salt e um hash criados por ela mesma**, gerados a partir de uma senha que ela conhece. Aí a comparação dá certo e `linha is not None` também. Resultado: login sem senha. Uma vantagem do sqlite3: o `execute()` recusa vários comandos de uma vez, então um `; DROP TABLE` não passa. Ainda assim, o risco de autenticação continua alto.

**Correção:** é só rejeitar a mudança e manter a consulta parametrizada que já estava lá. Ela já é a versão simples e correta. Se o objetivo era deixar o código mais legível, dá para escrever em uma linha sem perder a segurança:

```python
linha = conn.execute("SELECT salt, hash FROM usuarios WHERE usuario = ?", (usuario,)).fetchone()
```

**Validação:** esse é o ponto que vale levar para o seu pipeline.
- **Os testes não pegam essa regressão.** O `test_injecao_bloqueada` continuaria verde, porque os dois payloads de `ATAQUES` param na verificação da senha. Vale incluir um caso de `UNION` que injeta salt e hash conhecidos. Com a versão parametrizada ele precisa falhar no login, e com o diff precisa passar.
- **O Bandit provavelmente pega.** O job `bandit -r lab/02-corrigido` (`.github/workflows/devsecops.yml:27`) deve acusar a f-string montando SQL (regra B608), igual ele acusa a versão vulnerável. Isso é hipótese até rodar: aplique o diff numa branch e confirme que o job falha.

## Veredito: **Bloquear**

O achado é de severidade Alta e o ganho da mudança é nenhum. Para a pessoa autora, vale explicar com calma: tirar o `?` parece só estético, mas é exatamente esse parâmetro que mantém os dados separados do comando.

**Premissas e limites:** revisei só o diff, `lab/02-corrigido/app.py`, `lab/test_login.py` e o workflow. Não rodei os testes nem o Bandit. Considerei o cenário atual: laboratório local, banco em memória, entrada via `input()`.

**Próximo passo:** quer tentar escrever você mesmo o teste de `UNION` que pega essa regressão? Posso te guiar com dicas, uma de cada vez.
