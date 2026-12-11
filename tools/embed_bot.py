#!/usr/bin/env python3
"""Incorpora nella build il bot Telegram che riceve i log (comicoptimizer/segnalazione.py).

Legge REPORT_BOT_TOKEN e REPORT_CHAT_ID dall'ambiente (in GitHub Actions vengono dai secret del repository)
o, in locale, da tools/segnalazioni.env (righe NOME=valore; il file è in .gitignore). Scrive
comicoptimizer/_bot_data.py con il token mascherato: anche quel file è in .gitignore e non va MAI committato.
Senza token e chat non scrive niente (e toglie un _bot_data.py rimasto): il programma non propone l'invio.
Non stampa mai il token.
"""
import base64
import os
import re
import secrets
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USCITA = os.path.join(RADICE, "comicoptimizer", "_bot_data.py")
LOCALE = os.path.join(RADICE, "tools", "segnalazioni.env")
TOKEN = re.compile(r"^\d+:[A-Za-z0-9_-]{30,}$")
CHAT = re.compile(r"^-?\d+$")


def valori(env=os.environ, locale=LOCALE):
    v = {}
    if os.path.isfile(locale):
        for riga in open(locale, encoding="utf-8"):
            nome, _, valore = riga.strip().partition("=")
            if nome and not nome.startswith("#"):
                v[nome.strip()] = valore.strip().strip('"')
    v.update({k: env[k].strip() for k in ("REPORT_BOT_TOKEN", "REPORT_CHAT_ID") if env.get(k, "").strip()})
    return v.get("REPORT_BOT_TOKEN", ""), v.get("REPORT_CHAT_ID", "")


def testo_modulo(token, chat):
    grezzo = token.encode("ascii")
    maschera = secrets.token_bytes(len(grezzo))
    blob = bytes(a ^ b for a, b in zip(grezzo, maschera))
    return ("# Generato da tools/embed_bot.py: NON va committato.\n"
            f'E = "{base64.b64encode(maschera).decode()}"\n'
            f'F = "{base64.b64encode(blob).decode()}"\n'
            f'G = "{chat}"\n')


def main(env=os.environ, locale=LOCALE, uscita=USCITA):
    token, chat = valori(env, locale)
    if not (TOKEN.match(token) and CHAT.match(chat)):
        if os.path.exists(uscita):
            os.remove(uscita)                         # file generato da una build precedente, non dell'utente
        print("Bot dei log: token o chat mancanti o non validi, l'invio dei log resta spento")
        return 0
    with open(uscita, "w", encoding="utf-8") as f:
        f.write(testo_modulo(token, chat))
    print("Bot dei log incorporato")
    return 0


if __name__ == "__main__":
    sys.exit(main())
