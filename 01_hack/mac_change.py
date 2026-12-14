#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
MAC Address Changer - Linux

Modifica l'indirizzo MAC di un'interfaccia di rete Linux
utilizzando il comando ip (iproute2).

Richiede privilegi di root.

ATTENZIONE:
Utilizzare esclusivamente su interfacce proprie
o in ambienti di laboratorio autorizzati.
"""

import os
import re
import subprocess
import sys

# === CONFIGURAZIONE =================================

INTERFACCIA = "eth0"
NUOVO_MAC = "00:0c:29:9f:da:71"

# ====================================================


def is_valid_mac(addr):
    """Controlla il formato e la validità del MAC."""

    if not re.fullmatch(
        r"[0-9a-fA-F]{2}(:[0-9a-fA-F]{2}){5}",
        addr
    ):
        return False

    first_octet = int(addr[:2], 16)

    # Rifiuta indirizzi multicast e indirizzi tutti zero
    if first_octet & 1:
        return False

    if addr.lower() == "00:00:00:00:00:00":
        return False

    return True


def run(cmd):
    """Esegue un comando di sistema."""

    return subprocess.run(
        cmd,
        check=True,
        capture_output=True,
        text=True
    )


def get_current_mac(iface):
    """Legge il MAC attuale dell'interfaccia."""

    result = run(["ip", "link", "show", "dev", iface])

    match = re.search(
        r"link/ether\s+([0-9a-fA-F:]{17})",
        result.stdout
    )

    if match:
        return match.group(1)

    return None


def main():

    # Verifica privilegi amministrativi
    if os.geteuid() != 0:
        print("[!] Esegui lo script con sudo.")
        return 1

    # Verifica interfaccia
    if not INTERFACCIA:
        print("[!] Interfaccia non specificata.")
        return 1

    # Verifica indirizzo MAC
    if not is_valid_mac(NUOVO_MAC):
        print("[!] Indirizzo MAC non valido.")
        return 1

    interface_down = False

    try:

        # Lettura MAC originale
        current_mac = get_current_mac(INTERFACCIA)

        if not current_mac:
            print("[!] Impossibile leggere il MAC attuale.")
            return 2

        print(f"[i] Interfaccia: {INTERFACCIA}")
        print(f"[i] MAC originale: {current_mac}")
        print(f"[i] MAC richiesto: {NUOVO_MAC}")

        if current_mac.lower() == NUOVO_MAC.lower():
            print("[i] Il MAC richiesto è già impostato.")
            return 0

        # Disattivazione interfaccia
        print("[+] Disattivazione interfaccia...")

        run([
            "ip", "link", "set",
            "dev", INTERFACCIA, "down"
        ])

        interface_down = True

        # Modifica MAC
        print("[+] Modifica indirizzo MAC...")

        run([
            "ip", "link", "set",
            "dev", INTERFACCIA,
            "address", NUOVO_MAC
        ])

        # Riattivazione interfaccia
        print("[+] Riattivazione interfaccia...")

        run([
            "ip", "link", "set",
            "dev", INTERFACCIA, "up"
        ])

        interface_down = False

        # Verifica finale
        final_mac = get_current_mac(INTERFACCIA)

        print(f"[i] MAC finale: {final_mac}")

        if final_mac and final_mac.lower() == NUOVO_MAC.lower():
            print("[✓] MAC modificato correttamente.")
            return 0

        print("[!] Verifica del MAC non riuscita.")
        return 3

    except subprocess.CalledProcessError as error:

        print(f"[!] Errore comando di sistema: {error}")

        if error.stderr:
            print(error.stderr.strip())

        return 4

    except FileNotFoundError:

        print("[!] Comando 'ip' non trovato.")
        return 5

    except Exception as error:

        print(f"[!] Errore imprevisto: {error}")
        return 6

    finally:

        # Se lo script si interrompe mentre l'interfaccia
        # è disattivata, prova a riattivarla.
        if interface_down:
            print("[!] Tentativo di riattivazione interfaccia...")

            try:
                run([
                    "ip", "link", "set",
                    "dev", INTERFACCIA, "up"
                ])
            except subprocess.CalledProcessError:
                print("[!] Riattivazione non riuscita.")


if __name__ == "__main__":
    sys.exit(main())
