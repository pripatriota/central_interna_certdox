#!/usr/bin/env python3
"""Avisa que a Central Interna foi atualizada (e-mail e/ou comunicado no Discord).

Le o arquivo indicado em NOVIDADES_RESUMO (criado por gmud_novidades.py).
Cada canal so funciona se o segredo dele existir; sem nenhum, apenas escreve o texto na tela.
  E-mail:  SMTP_HOST, SMTP_PORT (587), SMTP_USER, SMTP_PASSWORD, EMAIL_ORIGEM, EMAIL_DESTINO (varios, separados por virgula)
  Discord: DISCORD_WEBHOOK_URL (webhook do canal onde o comunicado deve sair)
  Opcional: CENTRAL_URL (endereco da Central, citado no aviso)
"""
import json, os, smtplib, sys, urllib.request
from email.message import EmailMessage
from pathlib import Path

arq = os.environ.get("NOVIDADES_RESUMO", "")
if not (arq and Path(arq).exists()):
    sys.exit("Sem novidades para avisar.")
itens = json.loads(Path(arq).read_text(encoding="utf-8"))
url = os.environ.get("CENTRAL_URL", "").strip()

linhas = []
for i in itens:
    cards = ", ".join(c["key"] for c in i["cards"])
    linhas.append(f"• {i['t']} ({i['sis']} · {i['ver']} · {i['data']}) – {cards}\n  {i['d']}")
assunto = "Central Interna CertDox atualizada: " + (itens[0]["t"] if len(itens) == 1 else f"{len(itens)} novidades")
corpo = ("Olá!\n\nA área de Novidades da Central Interna CertDox foi atualizada com o que foi liberado em produção:\n\n"
         + "\n\n".join(linhas)
         + (f"\n\nConfira em: {url}" if url else "\n\nConfira na área Novidades da Central Interna.")
         + "\n\nEquipe de Produtos CertDox")

enviou = False
host, dest = os.environ.get("SMTP_HOST"), os.environ.get("EMAIL_DESTINO")
if host and dest:
    m = EmailMessage()
    m["Subject"], m["From"] = assunto, os.environ.get("EMAIL_ORIGEM") or os.environ.get("SMTP_USER", "")
    m["To"] = dest
    m.set_content(corpo)
    with smtplib.SMTP(host, int(os.environ.get("SMTP_PORT", "587")), timeout=60) as s:
        s.starttls()
        if os.environ.get("SMTP_USER"):
            s.login(os.environ["SMTP_USER"], os.environ.get("SMTP_PASSWORD", ""))
        s.send_message(m)
    print("E-mail enviado."); enviou = True

hook = os.environ.get("DISCORD_WEBHOOK_URL")
if hook:
    texto = f"📢 **{assunto}**\n\n" + "\n\n".join(linhas) + (f"\n\n{url}" if url else "")
    req = urllib.request.Request(hook, data=json.dumps({"content": texto[:1900]}).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "CentralInterna (aviso, 1.0)"})
    urllib.request.urlopen(req, timeout=60).read()
    print("Comunicado enviado no Discord."); enviou = True

if not enviou:
    print("Nenhum canal de aviso configurado. Texto do aviso:\n\n" + assunto + "\n\n" + corpo)
