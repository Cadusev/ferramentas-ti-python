# ============================================================
#  Monitor de Rede
#  Autor: Carlos Eduardo Severino da Silva
#  Descrição: Pinga equipamentos da rede e envia alerta por
#             e-mail se algum ficar fora do ar.
#  Bibliotecas: ping3, smtplib, schedule
# ============================================================

import smtplib
import schedule
import time
from email.mime.text import MIMEText
from ping3 import ping

# ─────────────────────────────────────────
#  CONFIGURAÇÕES — edite antes de rodar
# ─────────────────────────────────────────

EQUIPAMENTOS = {
    "Roteador":      "192.168.1.1",
    "PC Principal":  "192.168.1.100",
    "Google DNS":    "8.8.8.8",
}

EMAIL_REMETENTE = "seu_email@gmail.com"
EMAIL_SENHA     = "sua_senha_de_app"   # Senha de app do Gmail (não a senha normal)
EMAIL_DESTINO   = "destino@gmail.com"

INTERVALO_MINUTOS = 1   # Com que frequência verificar

# ─────────────────────────────────────────
#  FUNÇÕES
# ─────────────────────────────────────────

def esta_online(ip: str) -> bool:
    """Retorna True se o equipamento responder ao ping."""
    resultado = ping(ip, timeout=2)
    return resultado is not None and resultado is not False


def enviar_alerta(equipamento: str, ip: str) -> None:
    """Envia um e-mail de alerta quando um equipamento cai."""
    assunto = f"[ALERTA] {equipamento} está fora do ar!"
    corpo    = (
        f"O equipamento '{equipamento}' (IP: {ip}) "
        f"não está respondendo ao ping.\n\n"
        f"Verifique a conexão imediatamente."
    )

    msg = MIMEText(corpo, "plain", "utf-8")
    msg["Subject"] = assunto
    msg["From"]    = EMAIL_REMETENTE
    msg["To"]      = EMAIL_DESTINO

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as servidor:
            servidor.login(EMAIL_REMETENTE, EMAIL_SENHA)
            servidor.sendmail(EMAIL_REMETENTE, EMAIL_DESTINO, msg.as_string())
        print(f"  → Alerta enviado para {EMAIL_DESTINO}")
    except Exception as erro:
        print(f"  → Erro ao enviar e-mail: {erro}")


def verificar_rede() -> None:
    """Verifica todos os equipamentos e alerta os que estão offline."""
    print(f"\n[{time.strftime('%H:%M:%S')}] Verificando equipamentos...")

    for nome, ip in EQUIPAMENTOS.items():
        if esta_online(ip):
            print(f"  ✓ {nome} ({ip}) — online")
        else:
            print(f"  ✗ {nome} ({ip}) — OFFLINE")
            enviar_alerta(nome, ip)


# ─────────────────────────────────────────
#  EXECUÇÃO
# ─────────────────────────────────────────

if __name__ == "__main__":
    print("Monitor de Rede iniciado.")
    print(f"Verificando a cada {INTERVALO_MINUTOS} minuto(s). Pressione Ctrl+C para parar.\n")

    verificar_rede()   # Roda imediatamente ao iniciar

    schedule.every(INTERVALO_MINUTOS).minutes.do(verificar_rede)

    while True:
        schedule.run_pending()
        time.sleep(1)
