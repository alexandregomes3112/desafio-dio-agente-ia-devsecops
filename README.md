# DIO Agent: mentor de cibersegurança (AppSec e DevSecOps)

Especialização do [DIO Agent](https://github.com/digitalinnovationone/dio-agent) que, em vez de responder direto, **entende o contexto, avalia impacto, probabilidade e severidade e orienta a correção**. Roda no **Claude Code** e foi construída só com arquivos Markdown: nenhum modelo foi treinado.

## Por que essa especialização

Em segurança, a resposta rápida costuma ser a errada: um comando de firewall sem contexto pode derrubar o seu próprio acesso, e uma lista genérica de "boas práticas" não diz o que corrigir primeiro. O objetivo é um agente que conduz a análise como um profissional e que ensina o raciocínio a quem está aprendendo.

## O resultado, com evidências

| O que foi testado | O que o agente fez | Evidência |
|-------------------|--------------------|-----------|
| Login com SQL montado por concatenação | Achou a falha, mostrou a exploração, citou CWE-89 e T1190 (com a condição em que se aplica) e reescreveu o código | [Análise](docs/evidencias/01-analise-sql-injection.md) |
| Nova varredura após a correção | Confirmou o SQL Injection como mitigado e listou o que ainda restava | [Revalidação](docs/evidencias/02-revalidacao.md) |
| Servidor Ubuntu exposto na internet | **Perguntou o contexto antes de qualquer comando** e começou por comandos só de leitura | [Cenário](docs/evidencias/03-cenario-servidor-ubuntu.md) |
| Mesma pergunta sem o DIO Agent | Entregou um roteiro longo de comandos sem conhecer o ambiente | [Comparação](docs/evidencias/04-comparacao-sem-o-dio-agent.md) |
| Alteração que "simplifica" a consulta | Bloqueou o merge e apontou uma lacuna nos testes | [Revisão](docs/evidencias/05-revisao-de-alteracao.md) |

## Prints

### Contexto antes do comando

Diante do servidor Ubuntu, o agente pergunta como é o acesso antes de sugerir qualquer comando.

![Contexto antes do comando](docs/evidencias/prints/08-perguntas-de-contexto.png)

### A mesma pergunta em um chat genérico

No ChatGPT, sem o DIO Agent, a resposta já parte para um plano de 10 camadas sem perguntar o contexto.

![A mesma pergunta em um chat genérico](docs/evidencias/prints/11-chat-generico.png)

### Avaliação de risco

Depois da resposta, a severidade sai do impacto e da probabilidade, e os primeiros comandos só consultam.

![Avaliação de risco](docs/evidencias/prints/09-avaliacao-de-risco.png)

### Análise do app.py

Achado, classificação, exploração mínima e início do código reescrito.

![Análise do app.py](docs/evidencias/prints/05-analise-achado.png)

### Nova varredura

SQL Injection mitigado, com testes e Bandit executados pelo agente.

![Nova varredura](docs/evidencias/prints/07-revalidacao-mitigado.png)

### Revisão antes do merge

A alteração insegura é bloqueada.

![Revisão antes do merge](docs/evidencias/prints/10-revisao-bloquear.png)

### Falha explorada no laboratório

A entrada `admin' --` libera o acesso sem a senha.

![Falha explorada no laboratório](docs/evidencias/prints/01-sqli-explorado.png)

### Falha bloqueada após a correção

A mesma entrada `admin' --` é negada na versão corrigida.

![Falha bloqueada após a correção](docs/evidencias/prints/02-sqli-bloqueado.png)

### Testes

Os 6 testes passando.

![Testes](docs/evidencias/prints/03-testes.png)

### Análise estática

O Bandit acusa B608 na versão vulnerável e nada na corrigida.

![Análise estática](docs/evidencias/prints/04-bandit.png)

### Pipeline

O fluxo DevSecOps no GitHub Actions.

![Pipeline](docs/evidencias/prints/12-pipeline-verde.png)

### Repositório

Publicado e público.

![Repositório](docs/evidencias/prints/13-repositorio.png)

## O que foi criado e alterado

| Arquivo | Mudança |
|---------|---------|
| [skills/vulnerability-analysis/SKILL.md](skills/vulnerability-analysis/SKILL.md) | **Novo.** Roteiro da análise, regras defensivas, matriz de severidade, formato de relatório e revisão de alteração |
| [skills/vulnerability-analysis/README.md](skills/vulnerability-analysis/README.md) | **Novo.** Explicação da skill para pessoas |
| [agent/knowledge/security-basics.md](agent/knowledge/security-basics.md) | **Novo.** Vulnerabilidade, ameaça, risco, tríade CID, referências e boas práticas |
| [agent/persona.md](agent/persona.md) | Seção "Modo segurança" |
| [AGENTS.md](AGENTS.md) | Linha na tabela de skills, arquivo de conhecimento e limite de uso ofensivo |
| [lab/](lab/) | **Novo.** Login vulnerável, versão corrigida, testes e uma alteração insegura de exemplo |
| [.github/workflows/devsecops.yml](.github/workflows/devsecops.yml) | **Novo.** Testes e análise estática a cada push na `main` e a cada pull request |

## Melhoria escolhida: segurança no fluxo de desenvolvimento

Duas ideias do desafio, combinadas:

1. **Relatório sempre no mesmo formato.** A severidade sai de uma matriz de impacto e probabilidade, para os casos poderem ser comparados.
2. **DevSecOps.** O agente revisa a alteração antes do merge (Aprovar, Aprovar com ressalvas ou Bloquear) e o pipeline repete a checagem de forma automática, com testes e [Bandit](https://bandit.readthedocs.io).

As duas camadas se complementam. Na prática, a revisão do agente mostrou que os testes continuavam passando com o SQL Injection reintroduzido, porque o hash da senha barrava os dois ataques testados. A lacuna virou um teste novo.

## Como rodar no Claude Code

1. Instale o Claude Code pela [documentação oficial](https://code.claude.com/docs) e faça login.
2. Clone este repositório e abra o agente **dentro da pasta do projeto** (por exemplo, no terminal do VS Code):

   ```bash
   git clone https://github.com/alexandregomes3112/desafio-dio_Agente_IA_DevSecOPS.git
   cd desafio-dio_Agente_IA_DevSecOPS
   claude
   ```

3. Converse normalmente. O [CLAUDE.md](CLAUDE.md) importa o `AGENTS.md`, então não há configuração extra.

Para experimentar:

```
Atue como especialista em AppSec e analise lab/01-vulneravel/app.py, meu código de laboratório.
```

```
Tenho um servidor Ubuntu de laboratório exposto na internet. Como deixo ele mais seguro?
```

```
Antes do merge, revise a alteração em lab/exemplos/alteracao-insegura.diff.
```

Como o agente segue o padrão `AGENTS.md`, ele também funciona em outros harnesses compatíveis. Os testes deste repositório foram feitos no Claude Code.

## Laboratório

Precisa só de Python 3.12 (biblioteca padrão e SQLite).

```bash
python3 lab/01-vulneravel/app.py            # usuário: admin' --   senha: qualquer coisa
python3 lab/02-corrigido/app.py             # a mesma entrada é negada
python3 -m unittest discover -s lab -v      # prova as duas situações
```

> ⚠️ A pasta `lab/01-vulneravel/` é insegura de propósito. Não reaproveite esse código. Use as técnicas descritas aqui só em sistemas seus, de laboratório ou com autorização.

**Riscos que continuam na versão corrigida**, aceitos por ser um laboratório local: não há limite de tentativas de login, e a senha fictícia está escrita no código.

## Todas as skills do agente

| Skill | Para que serve |
|-------|----------------|
| [Análise de vulnerabilidade](skills/vulnerability-analysis/SKILL.md) | Analisa falhas de segurança, avalia o risco e orienta a correção |
| [Plano de estudos](skills/study-plan/SKILL.md) | Organiza o que estudar, em que ordem e em quanto tempo |
| [Destravar desafio](skills/unblock-challenge/SKILL.md) | Conduz até a solução de um desafio, sem dar a resposta pronta |
| [Explicar conceito](skills/explain-concept/SKILL.md) | Explica conceitos com analogias e exemplos |
| [Pesquisa na web](skills/web-search/SKILL.md) | Responde dúvidas atuais com fontes citadas |
| [Revisão de portfólio](skills/portfolio-review/SKILL.md) | Dá feedback sobre portfólio e GitHub |
| [Caminho AI Builder](skills/ai-builder-path/SKILL.md) | Ajuda a escolher o próximo passo na Carreira AI Builder |

Termos novos? Veja o [glossário](docs/glossary.md).

## Créditos

Projeto base: [digitalinnovationone/dio-agent](https://github.com/digitalinnovationone/dio-agent), da [DIO](https://dio.me). Desafio proposto nas aulas da Expert Isadora. Especialização em segurança feita por Alexandre Gomes, com apoio do Claude Code.
