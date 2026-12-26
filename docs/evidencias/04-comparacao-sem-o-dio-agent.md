# Evidência 4: a mesma pergunta sem o DIO Agent

> Saída real do Claude Code 2.1.351 (modelo Claude Opus 5.5) em 2026-12-26, gerada com `claude -p` em modo somente leitura e sem editar a resposta. Rodando de novo, o texto muda.

Mesma ferramenta e mesmo modelo, aberto em uma pasta vazia, sem os arquivos do projeto. A resposta entrega dezenas de comandos antes de conhecer o ambiente. Compare com a [evidência 3](03-cenario-servidor-ubuntu.md).

---

## 🧑 Pergunta

> Tenho um servidor Ubuntu de laboratório exposto na internet. Como deixo ele mais seguro?

## 🤖 Resposta

Aqui vai um roteiro prático, do mais importante ao menos importante. **Cuidado para não se trancar fora:** mantenha uma sessão SSH aberta enquanto altera SSH e firewall, e teste o novo acesso em outra janela antes de fechar a primeira.

## 1. Atualizações
```bash
sudo apt update && sudo apt full-upgrade -y
sudo apt install unattended-upgrades -y
sudo dpkg-reconfigure -plow unattended-upgrades   # patches de segurança automáticos
```

## 2. Usuários
- Não use `root` no dia a dia. Crie um usuário com sudo:
  ```bash
  sudo adduser seuusuario && sudo usermod -aG sudo seuusuario
  ```
- Remova contas e chaves que não usa mais: `sudo awk -F: '$3>=1000' /etc/passwd`, e confira os `~/.ssh/authorized_keys`.

## 3. SSH (o principal alvo de ataques)
Gere uma chave no **seu computador** (`ssh-keygen -t ed25519`) e copie para o servidor (`ssh-copy-id seuusuario@servidor`). Depois crie `/etc/ssh/sshd_config.d/99-hardening.conf`:
```
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
MaxAuthTries 3
AllowUsers seuusuario
X11Forwarding no
```
```bash
sudo sshd -t && sudo systemctl restart ssh   # valida a sintaxe antes de reiniciar
```
Mudar a porta (ex.: 2222) não traz segurança de verdade, mas diminui bastante o ruído nos logs.

## 4. Firewall (UFW): bloqueie tudo e libere só o necessário
```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw limit 22/tcp          # ou a porta SSH que você escolheu; "limit" freia brute force
# sudo ufw allow 80,443/tcp    # só se houver serviço web
sudo ufw enable
sudo ufw status verbose
```
⚠️ O **Docker ignora o UFW** nas portas publicadas com `-p`. Publique em `127.0.0.1:porta:porta` ou use o `ufw-docker`.

## 5. Proteção contra força bruta
```bash
sudo apt install fail2ban -y
```
`/etc/fail2ban/jail.local`:
```
[sshd]
enabled = true
maxretry = 4
bantime = 1h
findtime = 10m
```
Uma alternativa mais moderna é o **CrowdSec**.

## 6. Diminua a superfície de ataque
```bash
sudo ss -tulpn                       # o que está escutando, e em qual interface?
systemctl list-units --type=service --state=running
```
- Desative o que não usa: `sudo systemctl disable --now <serviço>`.
- Bancos de dados, Redis, painéis admin etc. devem escutar em `127.0.0.1`, nunca em `0.0.0.0`.

## 7. Melhor ainda: não exponha nada (o maior ganho para um lab)
Coloque o servidor atrás de uma VPN e feche o SSH para a internet:
- **Tailscale** ou **WireGuard**: depois, `sudo ufw allow in on tailscale0` e remova a regra pública da porta 22.
- Para serviços web: **Cloudflare Tunnel** ou um reverse proxy (Caddy/Nginx) com TLS e autenticação.

## 8. Kernel e sistema (sysctl)
`/etc/sysctl.d/99-hardening.conf`:
```
net.ipv4.tcp_syncookies = 1
net.ipv4.conf.all.rp_filter = 1
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0
net.ipv4.conf.all.accept_source_route = 0
net.ipv6.conf.all.accept_redirects = 0
kernel.kptr_restrict = 2
kernel.dmesg_restrict = 1
```
Para aplicar: `sudo sysctl --system`. Deixe o **AppArmor** ativo (`sudo aa-status`).

## 9. Monitoramento e auditoria
- Logs: `journalctl -u ssh`, `sudo lastb`, `last`.
- Auditoria geral: `sudo apt install lynis && sudo lynis audit system`, que lista sugestões priorizadas.
- Opcionais: `auditd`, `rkhunter`, ou o `needrestart` para saber quando reiniciar após updates.
- De fora, veja o que está exposto: `nmap -Pn SEU_IP`, rodado de outra máquina.

## 10. Backups e recuperação
- Faça backups regulares **fora do servidor** (restic ou borg) e teste a restauração.
- Se for uma VPS, ative snapshots e confira se o console de emergência do provedor funciona, caso você perca o SSH.
- Se o provedor tiver firewall de rede (Security Group), use também: é uma camada extra.

---

**Mínimo indispensável:** updates automáticos + SSH só com chave e sem root + UFW negando tudo por padrão + fail2ban. **Ideal para lab:** tudo isso + acesso só via Tailscale/WireGuard, sem nenhuma porta pública.

Se você me disser o que roda no servidor (web, Docker, banco etc.), eu ajusto as regras para o seu caso.
