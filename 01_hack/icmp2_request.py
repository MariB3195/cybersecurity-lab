#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ICMP Packet Analysis - Scapy

Invia un ICMP Echo Request e analizza la risposta ricevuta.

Configurazione:
- IP sorgente: automatico
- IP destinazione: 127.0.0.1
- Interfaccia: lo
- Timeout: 3 secondi
- TTL: 64

Obiettivi didattici:
- Comprendere il protocollo IPv4.
- Analizzare il protocollo ICMP.
- Esaminare il payload.
- Visualizzare il pacchetto in formato esadecimale.

Ambiente: Kali Linux su VMware Workstation Pro.
"""

import os
import sys

from scapy.all import (
    IP,
    ICMP,
    sr1,
    conf,
    hexdump,
    get_if_addr,
    get_if_list
)

# === PARAMETRI =================================

DST_IP = "127.0.0.1"
IFACE = "lo"

TIMEOUT = 3
TTL = 64

PAYLOAD = b"ping-test-scapy"

ICMP_ID = 0x1234
ICMP_SEQ = 1

# ===============================================


def explain_ip(ip):
    """Analizza i principali campi dell'header IPv4."""

    lines = [
        f"--- Livello IP (IPv{ip.version}) ---",
        f"version = {ip.version}",
        f"ihl = {ip.ihl}",
        f"tos = {ip.tos}",
        f"len = {ip.len}",
        f"id = {ip.id}",
        f"flags = {ip.flags}",
        f"frag = {ip.frag}",
        f"ttl = {ip.ttl}",
        f"proto = {ip.proto}",
        f"chksum = {ip.chksum}",
        f"src = {ip.src}",
        f"dst = {ip.dst}",
        f"options = {ip.options}"
    ]

    return "\n".join(lines)


def explain_icmp(icmp):
    """Analizza i principali campi dell'header ICMP."""

    lines = [
        "--- Livello ICMP ---",
        f"type = {icmp.type}",
        f"code = {icmp.code}",
        f"chksum = {icmp.chksum}",
        f"id = {icmp.id}",
        f"seq = {icmp.seq}"
    ]

    return "\n".join(lines)


def explain_payload(pkt):
    """Analizza i dati contenuti nel pacchetto."""

    data = bytes(pkt[ICMP].payload)

    print("--- Payload ---")
    print(f"Lunghezza: {len(data)} byte")

    if data:
        print(
            "Testo:",
            repr(data.decode("utf-8", errors="replace"))
        )

        print(
            "HEX:",
            " ".join(f"{byte:02x}" for byte in data[:32])
        )

    else:
        print("Payload vuoto")


def main():

    # Verifica dei privilegi amministrativi
    if os.geteuid() != 0:
        print("[!] Esegui lo script con sudo.")
        return 1

    # Disabilita i messaggi automatici di Scapy
    conf.verb = 0

    try:

        # Verifica che l'interfaccia esista
        if IFACE not in get_if_list():
            print(f"[!] Interfaccia {IFACE} non trovata.")
            return 2

        # Rilevamento automatico IP sorgente
        SRC_IP = get_if_addr(IFACE)

        if not SRC_IP or SRC_IP == "0.0.0.0":
            print("[!] Impossibile individuare l'IP sorgente.")
            return 2

        print(
            f"[*] Invio ICMP Echo Request "
            f"da {SRC_IP} a {DST_IP} su {IFACE}..."
        )

        # Costruzione del livello IP
        ip_layer = IP(
            src=SRC_IP,
            dst=DST_IP,
            ttl=TTL
        )

        # Costruzione della richiesta ICMP
        icmp_request = ICMP(
            type=8,
            code=0,
            id=ICMP_ID,
            seq=ICMP_SEQ
        )

        # Assemblaggio del pacchetto
        packet = ip_layer / icmp_request / PAYLOAD

        # Invio e attesa della risposta
        response = sr1(
            packet,
            iface=IFACE,
            timeout=TIMEOUT,
            verbose=0
        )

        if response is None:
            print("[!] Nessuna risposta ricevuta (timeout).")
            print("[*] Verifica rete, routing e filtri ICMP.")
            return 3

        # Verifica dei livelli ricevuti
        if not response.haslayer(IP) or not response.haslayer(ICMP):
            print("[!] Risposta IP/ICMP non valida.")
            return 4

        # Verifica Echo Reply
        received_icmp = response[ICMP]

        if received_icmp.type != 0 or received_icmp.code != 0:
            print("[!] Messaggio ricevuto diverso da Echo Reply.")
            return 4

        # Verifica identificativo e sequenza
        if (
            received_icmp.id != ICMP_ID
            or received_icmp.seq != ICMP_SEQ
        ):
            print("[!] Identificativo o sequenza non corrispondenti.")
            return 4

        print("\n[+] Risposta ICMP Echo Reply ricevuta!")

        # Analisi del pacchetto IP
        print("\n--- ANALISI DEL PACCHETTO ---\n")
        print(explain_ip(response[IP]))

        # Analisi del pacchetto ICMP
        print()
        print(explain_icmp(received_icmp))

        # Analisi payload
        print()
        explain_payload(response)

        # Riepilogo
        print("\n--- RIEPILOGO ---")
        print(response.summary())

        # Visualizzazione esadecimale
        print("\n--- HEXDUMP ---")
        hexdump(response)

        return 0

    except OSError as error:
        print(f"[!] Errore di sistema: {error}")
        return 5

    except Exception as error:
        print(f"[!] Errore imprevisto: {error}")
        return 6


if __name__ == "__main__":
    sys.exit(main())
