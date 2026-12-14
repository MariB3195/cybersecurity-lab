#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
TCP Server - Python Socket

Avvia un server TCP locale sulla porta 5678
e riceve messaggi inviati dai client.

Configurazione:
- Host: 127.0.0.1
- Porta: 5678
- Connessioni in coda: 5
- Buffer di ricezione: 1024 byte

Obiettivi didattici:
- Comprendere il funzionamento di un server TCP.
- Mettere una socket in ascolto.
- Accettare connessioni client.
- Ricevere e decodificare dati.
- Gestire le connessioni TCP.

Ambiente: Kali Linux su VMware Workstation Pro.
"""

import socket
import sys

# === PARAMETRI ============================

HOST = "127.0.0.1"
PORT = 5678

BACKLOG = 5
BUFFER_SIZE = 1024

# ==========================================


def main():

    try:

        # Creazione della socket TCP IPv4
        with socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        ) as server:

            # Permette di riutilizzare la porta
            server.setsockopt(
                socket.SOL_SOCKET,
                socket.SO_REUSEADDR,
                1
            )

            # Associazione della socket a IP e porta
            server.bind((HOST, PORT))

            # Avvio dell'ascolto
            server.listen(BACKLOG)

            print(f"[*] Server TCP attivo su {HOST}:{PORT}")
            print("[*] In attesa di connessioni...")
            print("[*] Premi CTRL+C per terminare.")

            while True:

                # Accettazione della connessione client
                conn, addr = server.accept()

                with conn:

                    print(f"\n[+] Connessione da {addr}")

                    chunks = []

                    # Ricezione dei dati
                    while True:

                        data = conn.recv(BUFFER_SIZE)

                        if not data:
                            break

                        chunks.append(data)

                    # Ricostruzione del messaggio
                    raw_message = b"".join(chunks)

                    message = raw_message.decode(
                        "utf-8",
                        errors="replace"
                    )

                    print(
                        f"[+] Ricevuti {len(raw_message)} byte"
                    )

                    print(f"[+] Messaggio: {message!r}")

                    print("[*] Connessione client terminata.")

    except KeyboardInterrupt:

        print("\n[*] Arresto del server richiesto.")
        return 0

    except OSError as error:

        print(f"[!] Errore di rete: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
