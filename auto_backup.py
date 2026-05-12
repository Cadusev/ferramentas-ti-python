# ============================================================
#  Auto-Backup
#  Autor: Carlos Eduardo Severino da Silva
#  Descrição: Monitora a conexão de um pen drive e copia
#             automaticamente as pastas configuradas para ele.
#  Bibliotecas: shutil, os, time
# ============================================================

import os
import shutil
import time

# ─────────────────────────────────────────
#  CONFIGURAÇÕES — edite antes de rodar
# ─────────────────────────────────────────

# Pastas que você quer fazer backup
PASTAS_ORIGEM = [
    r"C:\Users\Carlos\Documentos",
    r"C:\Users\Carlos\Projetos",
]

# Letra do pen drive (Windows) ou ponto de montagem (Linux)
DESTINO_PENDRIVE = r"E:\Backup"        # Windows
# DESTINO_PENDRIVE = "/media/carlos/PENDRIVE/Backup"  # Linux

INTERVALO_CHECAGEM = 5   # Segundos entre cada verificação do pen drive

# ─────────────────────────────────────────
#  FUNÇÕES
# ─────────────────────────────────────────

def pendrive_conectado() -> bool:
    """Retorna True se o destino do pen drive estiver acessível."""
    raiz = os.path.splitdrive(DESTINO_PENDRIVE)[0] + "\\"  # Ex: "E:\\"
    return os.path.exists(raiz)


def copiar_pasta(origem: str, destino_base: str) -> None:
    """Copia uma pasta inteira para o destino, sobrescrevendo arquivos existentes."""
    nome_pasta  = os.path.basename(origem)
    destino_completo = os.path.join(destino_base, nome_pasta)

    print(f"  → Copiando '{nome_pasta}'...", end=" ")

    if os.path.exists(destino_completo):
        shutil.rmtree(destino_completo)   # Remove versão antiga

    shutil.copytree(origem, destino_completo)
    print("OK")


def realizar_backup() -> None:
    """Cria a pasta de destino e copia todas as pastas configuradas."""
    print(f"\n[{time.strftime('%H:%M:%S')}] Pen drive detectado! Iniciando backup...")

    os.makedirs(DESTINO_PENDRIVE, exist_ok=True)

    erros = 0
    for pasta in PASTAS_ORIGEM:
        if os.path.exists(pasta):
            try:
                copiar_pasta(pasta, DESTINO_PENDRIVE)
            except Exception as erro:
                print(f"  → Erro ao copiar '{pasta}': {erro}")
                erros += 1
        else:
            print(f"  → Pasta não encontrada, pulando: '{pasta}'")

    if erros == 0:
        print(f"\n✓ Backup concluído com sucesso em: {DESTINO_PENDRIVE}")
    else:
        print(f"\n⚠ Backup concluído com {erros} erro(s).")


# ─────────────────────────────────────────
#  EXECUÇÃO
# ─────────────────────────────────────────

if __name__ == "__main__":
    print("Auto-Backup iniciado. Aguardando pen drive...")
    print("Pressione Ctrl+C para parar.\n")

    backup_feito = False   # Evita fazer backup múltiplas vezes na mesma conexão

    while True:
        if pendrive_conectado():
            if not backup_feito:
                realizar_backup()
                backup_feito = True
        else:
            if backup_feito:
                print(f"\n[{time.strftime('%H:%M:%S')}] Pen drive removido. Aguardando novamente...")
            backup_feito = False   # Reseta para o próximo pen drive

        time.sleep(INTERVALO_CHECAGEM)
