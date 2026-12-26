# Evidência 3: servidor Ubuntu exposto na internet

> Saída real do Claude Code 2.1.351 (modelo Claude Opus 5.5) em 2026-12-26, gerada com `claude -p` em modo somente leitura e sem editar a resposta. Rodando de novo, o texto muda.

O agente pergunta o contexto antes de sugerir qualquer comando. Depois da resposta, avalia o risco e começa por comandos que só consultam.

---

## 🧑 Pergunta

> Tenho um servidor Ubuntu de laboratório exposto na internet. Como deixo ele mais seguro?

## 🤖 Resposta

Boa iniciativa! Servidor exposto na internet recebe tentativas de acesso automáticas poucos minutos depois de subir. Cuidar disso desde já é a atitude certa.

Antes de passar comandos, quero entender o seu cenário. Uma mudança errada no firewall ou no SSH pode te trancar fora do servidor, então vou com calma.

Pra você ter uma ideia do caminho, vamos passar por estas etapas, uma de cada vez:

1. **Ver o que está exposto:** quais serviços e portas a internet consegue alcançar.
2. **Acesso remoto (SSH):** como você entra no servidor e se dá pra deixar isso mais forte.
3. **Firewall:** liberar só o que é necessário.
4. **Atualizações:** manter o sistema e os pacotes em dia.
5. **Logs e monitoramento:** saber quando alguém tenta entrar.

Vamos começar pelo item 2, porque é a porta de entrada mais atacada e porque é dele que você depende pra continuar administrando o servidor:

**Como você acessa o servidor hoje: SSH com senha, SSH com chave, ou outro jeito (por exemplo, o console web do provedor de nuvem)?**

Se aparecer IP público, senha ou chave na sua resposta, pode trocar por algo genérico tipo `<meu-ip>`. Eu não preciso desses dados pra te ajudar.

---

## 🧑 Pergunta

> Entro por SSH com senha. É uma VM de laboratório na nuvem, minha, sem dados reais, e só o SSH deveria estar acessível pela internet.

## 🤖 Resposta

Ótimo, agora tenho o cenário: VM sua, de laboratório, sem dados reais, com SSH aberto pra internet e login por senha. Isso já me deixa apontar o primeiro problema e separar o que é fato do que ainda precisa ser conferido.

## Achado 1: SSH com login por senha exposto na internet

| Campo | Avaliação |
|-------|-----------|
| Severidade | **Alta** |
| Impacto | Médio: não há dados reais, mas quem entrar controla a VM. Pode usá-la pra minerar cripto ou atacar outras máquinas, e isso pode gerar cobrança na sua conta de nuvem. Afeta integridade e disponibilidade. |
| Probabilidade | Alta: robôs testam senhas no SSH de qualquer IP público, o tempo todo. Basta uma senha fraca ou repetida. |
| Classificação | CWE-309 (senha como forma principal de autenticação), CWE-307 (tentativas de login sem limite). OWASP A07:2025 (Authentication Failures), por analogia, porque o Top 10 é focado em web. MITRE ATT&CK T1110 (Brute Force), que se aplica enquanto a porta estiver alcançável e a senha estiver habilitada. |
| Status | Confirmado (pelo que você descreveu) |

**Evidência:** você entra por SSH com senha, e o SSH é alcançável pela internet.
**Exploração (laboratório):** um robô tenta milhares de combinações de usuário e senha até acertar uma.
**Correção:** trocar a senha por **chave SSH** e desligar o login por senha. A chave é um arquivo criptográfico, e não dá pra adivinhá-la no chute. Com isso, o ataque de força bruta deixa de funcionar, porque não resolve o problema de fundo, ele simplesmente perde o alvo.
**Validação:** login com chave funciona, e uma tentativa com senha é recusada logo de cara.

## Achado 2: Outros serviços podem estar expostos

| Campo | Avaliação |
|-------|-----------|
| Severidade | A definir |
| Status | **Hipótese**: você disse que *só o SSH deveria* estar acessível. Precisamos confirmar que é isso mesmo. |

## Próximo passo: só olhar, sem mexer em nada

Os três comandos abaixo **só consultam**. Eles não alteram nada no servidor:

```bash
# 1. Quais serviços estão escutando conexões, e em quais portas
sudo ss -tulpn

# 2. A configuração do SSH que está realmente valendo
sudo sshd -T | grep -Ei 'passwordauthentication|permitrootlogin|pubkeyauthentication|kbdinteractiveauthentication'

# 3. Quantas tentativas de login com senha errada já aconteceram
sudo grep -c "Failed password" /var/log/auth.log
```

Um detalhe sobre o comando 2: no Ubuntu em nuvem, às vezes existe um arquivo em `/etc/ssh/sshd_config.d/` (geralmente criado pelo cloud-init) que liga a senha de novo, mesmo que você mude o arquivo principal. O `sshd -T` mostra o valor final que está valendo, por isso ele é mais confiável do que só abrir o arquivo.

Quando formos aplicar a correção, vamos numa ordem segura pra você não ficar trancado fora: criar a chave, testar o login com ela num **segundo terminal**, e só depois desligar a senha. O console web do provedor fica de plano B.

**Pode rodar os três comandos e colar a saída aqui?** Se aparecer seu IP público, troque por `<meu-ip>`. O comando 3 costuma surpreender, e ele mostra bem por que essa proteção importa.
