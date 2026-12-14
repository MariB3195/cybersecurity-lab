#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Invia un ICMP Echo Request con Scapy e analizza
la risposta ricevuta, mostrando i campi IP e ICMP.

Sorgente: IP automatico dell'interfaccia
Destinazione: 1.1.1.1
Interfaccia: eth0
"""

import os
import sys

from scapy.all import IP, ICMP, sr1, conf, hexdump


# === PARAMETRI =====================

DST_IP = "1.1.1.1"
IFACE = "eth0"
TIMEOUT = 3
TTL = 64
PAYLOAD = b"ping-test-scapy"

# ==================================


def explain_ip(ip):
    """Spiega i campi principali dell'header IP."""

    lines = []

    lines.append(f"--- Livello IP (IPv{ip.version}) ---")
    lines.append(f"version = {ip.version}")
    lines.append(f"ihl = {ip.ihl}")
    lines.append(f"tos = {ip.tos}")
    lines.append(f"len = {ip.len}")
    lines.append(f"id = {ip.id}")
    lines.append(f"flags = {ip.flags}")
    lines.append(f"frag = {ip.frag}")
    lines.append(f"ttl = {ip.ttl}")
    lines.append(f"proto = {ip.proto}")
    lines.append(f"chksum = {ip.chksum}")
    lines.append(f"src = {ip.src}")
    lines.append(f"dst = {ip.dst}")
    lines.append(f"options = {ip.options}")

    return "\n".join(lines)


def explain_icmp(icmp):
    """Spiega i campi principali dell'header ICMP."""

    lines = []

    lines.append("--- Livello ICMP ---")
    lines.append(f"type = {icmp.type}")
    lines.append(f"code = {icmp.code}")
    lines.append(f"chksum = {icmp.chksum}")

    if hasattr(icmp, "id"):
        lines.append(f"id = {icmp.id}")

    if hasattr(icmp, "seq"):
        lines.append(f"seq = {icmp.seq}")

    return "\n".join(lines)


def explain_payload(pkt):
    """Mostra i dati trasportati dal pacchetto ICMP."""

    data = bytes(pkt[ICMP].payload)

    print("--- Payload ---")
    print(f"Lunghezza: {len(data)} byte")

    if data:
        print(f"Testo: {data.decode('utf-8', errors='replace')!r}")
        print("HEX:", " ".join(f"{b:02x}" for b in data[:32]))
    else:
        print("Payload vuoto")


def main():

    # Verifica privilegi amministrativi
    if hasattr(os, "geteuid") and os.geteuid() != 0:
        print("[!] Esegui lo script con sudo.")
        return 1

    conf.verb = 0

    try:

        # Rilevamento automatico IP sorgente
        route = conf.route.route(DST_IP, dev=IFACE)

        SRC_IP = route[1]

        if not SRC_IP or SRC_IP == "0.0.0.0":
            print("[!] Impossibile individuare l'IP sorgente.")
            return 2

        print(
            f"[*] Invio ICMP Echo Request da "
            f"{SRC_IP} a {DST_IP} su {IFACE}..."
        )

        # Costruzione pacchetto
        ip_layer = IP(
            src=SRC_IP,
            dst=DST_IP,
            ttl=TTL
        )

        icmp_request = ICMP(
            type=8,
            code=0,
            id=0x1234,
            seq=1
        )

        packet = ip_layer / icmp_request / PAYLOAD

        # Invio e attesa risposta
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

        if not response.haslayer(IP) or not response.haslayer(ICMP):
            print("[!] Risposta ricevuta, ma non è una risposta IP/ICMP valida.")
            return 4

        if response[ICMP].type != 0:
            print("[!] Ricevuto un messaggio ICMP diverso da Echo Reply.")
            print(response.summary())
            return 4

        print("\n[+] Risposta ICMP Echo Reply ricevuta!")
        print("\n--- ANALISI DEL PACCHETTO ---\n")

        # Analisi IP
        print(explain_ip(response[IP]))

        print()

        # Analisi ICMP
        print(explain_icmp(response[ICMP]))

        print()

        # Analisi payload
        explain_payload(response)

        print("\n--- RIEPILOGO ---")
        print(response.summary())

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
