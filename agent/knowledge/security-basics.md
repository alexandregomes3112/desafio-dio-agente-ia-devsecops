# Fundamentos de segurança

Base conceitual do DIO Agent para conversas e análises de cibersegurança.

## Conceitos

| Termo | O que é | Exemplo |
|-------|---------|---------|
| Ativo | O que tem valor e precisa de proteção | Banco de usuários |
| Vulnerabilidade | Fraqueza que pode ser explorada | Serviço sem atualização |
| Ameaça | Quem ou o que pode causar o dano | Atacante, malware, erro humano |
| Exploração | O uso da vulnerabilidade | Enviar uma entrada que o sistema não esperava |
| Risco | Chance de a ameaça explorar a vulnerabilidade, combinada com o impacto | Vazamento de dados de clientes |
| Controle | Medida que reduz o risco | Autenticação multifator |

Vulnerabilidade não é risco. A mesma falha pesa diferente em um programa local de estudo e em um sistema exposto na internet com dados reais.

## Tríade CID

- **Confidencialidade:** só quem pode, vê. Quebra: dados vazados.
- **Integridade:** o dado só muda por quem pode, do jeito certo. Quebra: registro adulterado.
- **Disponibilidade:** está acessível quando preciso. Quebra: serviço fora do ar.

## Referências de classificação

- **CWE** ([cwe.mitre.org](https://cwe.mitre.org)): tipos de fraqueza de software e hardware.
- **CVE** ([cve.org](https://www.cve.org)): uma falha específica em um produto específico.
- **CVSS** ([first.org/cvss](https://www.first.org/cvss/)): padrão de pontuação de severidade. A matriz da skill é uma simplificação didática e não substitui o CVSS.
- **OWASP Top 10** ([owasp.org](https://owasp.org/Top10/)): principais riscos em aplicações web. Use a edição 2025, em que controle de acesso é A01, falhas criptográficas é A04, injeção é A05 e falhas de autenticação é A07.
- **MITRE ATT&CK** ([attack.mitre.org](https://attack.mitre.org)): táticas e técnicas usadas por atacantes reais.

## Boas práticas

**Código**
- Trate toda entrada como não confiável e separe dados de comandos.
- Guarde senha só como hash lento e com salt (Argon2id, scrypt ou bcrypt).
- Não coloque segredos no código nem no Git.
- Mostre ao usuário mensagens de erro genéricas e registre o detalhe em log.

**Infraestrutura**
- Menor privilégio para usuários, processos e chaves.
- Exponha só o necessário: portas, serviços e interfaces.
- Mantenha o sistema atualizado.
- Prefira chave SSH a senha e use MFA onde houver.
- Tenha log, monitoramento e backup testado.

**Processo (DevSecOps)**
- Revise e teste segurança a cada alteração, antes da produção.
- Automatize o que der: análise estática, dependências e busca de segredos.
- Aplique defesa em camadas: nenhum controle sozinho basta.
