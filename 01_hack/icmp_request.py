#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ICMP Echo Request - Scapy

Invia una richiesta ICMP Echo Request e attende
una risposta ICMP Echo Reply.

Configurazione di test:
- IP destinazione: 127.0.0.1 (localhost)
- Interfaccia: lo
- TTL: 64
- Timeout: 2 secondi

Obiettivo didattico:
Comprendere la struttura dei pacchetti IPv4 e ICMP
e utilizzare Scapy per inviare e analizzare pacchetti.

Ambiente:
Kali Linux su VMware Workstation Pro.

Utilizzo esclusivamente in laboratorio autorizzato.
"""

import os
import sys

from scapy.all import IP, ICMP, sr1, conf

# === PARAMETRI ==================================

DST_IP = "127.0.0.1"
IFACE = "lo"

TIMEOUT = 2
TTL = 64

PAYLOAD = b"ping-test-scapy"

# ================================================


def main():

    # Verifica dei privilegi di amministratore
    if os.geteuid() != 0:
        print("[!] Esegui lo script con sudo.")
        return 1

    # Disabilita i messaggi dettagliati di Scapy
    conf.verb = 0

    # Costruzione del pacchetto IP
    ip_layer = IP(
        dst=DST_IP,
        ttl=TTL
    )

    # Costruzione del pacchetto ICMP Echo Request
    icmp_req = ICMP(
        type=8,
        id=0x1234,
        seq=1
    )

    # Assemblaggio dei livelli:
    # IP / ICMP / Payload
    packet = ip_layer / icmp_req / PAYLOAD

    print(
        f"[*] Invio ICMP Echo Request "
        f"verso {DST_IP} su {IFACE}..."
    )

    try:

        # Invio del pacchetto e attesa della risposta
        response = sr1(
            packet,
            iface=IFACE,
            timeout=TIMEOUT,
            verbose=0
        )

        if response is None:
            print("[!] Nessuna risposta ricevuta.")
            return 2

        # Verifica che la risposta contenga ICMP
        if not response.haslayer(ICMP):
            print("[!] Risposta ricevuta, ma non è ICMP.")
            return 3

        # Verifica ICMP Echo Reply (type 0)
        if response[ICMP].type != 0:
            print("[!] Risposta ICMP diversa da Echo Reply.")
            response.show()
            return 4

        print("[+] ICMP Echo Reply ricevuta!")

        # Visualizzazione dei dettagli
        print("\n--- ANALISI DEL PACCHETTO ---")
        response.show()

        print("\n--- RIEPILOGO ---")
        print(response.summary())

        return 0

    except PermissionError:
        print("[!] Permesso negato: utilizza sudo.")
        return 5

    except OSError as error:
        print(f"[!] Errore di sistema: {error}")
        return 6

    except Exception as error:
        print(f"[!] Errore imprevisto: {error}")
        return 7


if __name__ == "__main__":
    sys.exit(main())
