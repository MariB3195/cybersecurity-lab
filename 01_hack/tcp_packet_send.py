#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
TCP Client - Python Socket

Stabilisce una connessione TCP verso un server locale
e invia un messaggio di testo.

Configurazione:
- Host: 127.0.0.1
- Porta: 5678
- Timeout: 5 secondi

Obiettivi didattici:
- Comprendere il funzionamento delle socket TCP.
- Creare una connessione client-server.
- Trasmettere dati attraverso una connessione TCP.
- Gestire errori di connessione.

Ambiente: Kali Linux su VMware Workstation Pro.
"""

import socket
import sys

# === PARAMETRI ============================

HOST = "127.0.0.1"
PORT = 5678
MESSAGE = "ciao"
TIMEOUT = 5

# ==========================================


def main():

    print(f"[*] Connessione al server {HOST}:{PORT}...")

    try:

        # Creazione della connessione TCP
        with socket.create_connection(
            (HOST, PORT),
            timeout=TIMEOUT
        ) as sock:

            print("[+] Connessione TCP stabilita.")

            # Conversione del testo in byte
            data = MESSAGE.encode("utf-8")

            # Invio del messaggio
            sock.sendall(data)

            print(
                f"[+] Inviati {len(data)} byte "
                f"a {HOST}:{PORT}"
            )

            print(f"[i] Messaggio: {MESSAGE!r}")

        print("[+] Connessione chiusa correttamente.")

        return 0

    except ConnectionRefusedError:
        print("[!] Connessione rifiutata.")
        print("[*] Verifica che il server sia attivo.")
        return 1

    except socket.timeout:
        print("[!] Timeout durante la connessione.")
        return 2

    except OSError as error:
        print(f"[!] Errore di rete: {error}")
        return 3


if __name__ == "__main__":
    sys.exit(main())
