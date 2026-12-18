#!/usr/bin/env python3
"""Le os avisos do canal gmud (Discord) e propoe novidades para a Central Interna.

Uso:
  python scripts/gmud_novidades.py                 # le o Discord (precisa de DISCORD_BOT_TOKEN e DISCORD_CHANNEL_ID)
  python scripts/gmud_novidades.py --arquivo msg.txt   # teste local com o texto de um aviso (nao usa o Discord)

Gera/atualiza: novidades.js (lista de novidades) e formularios.js (links dos formularios de homologacao).
Se ANTHROPIC_API_KEY existir, o titulo e o resumo sao escritos com IA; senao, usa o texto do proprio aviso.
"""
import argparse, json, os, re, sys, unicodedata, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
NOV = RAIZ / "novidades.js"
FORM = RAIZ / "formularios.js"
ESTADO = RAIZ / "data" / "discord-ultimo-id.txt"
NOVAS = []
FUSO = ZoneInfo("America/Sao_Paulo")
CARD = re.compile(r"^\s*([A-Z]{2,5}-\d+)\s*[-–—:]\s*(.+?)\s*$")


def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def limpa(s):
    # tira emojis e simbolos do inicio da linha
    return re.sub(r"^[^\w\[\(]+", "", s.strip()).strip()


def titulo_card(t):
    """Tira o prefixo entre colchetes e deixa so o que o card faz."""
    t = re.sub(r"^\s*(\[[^\]]*\]\s*[-–—:]?\s*)+", "", t).strip()
    t = re.sub(r"^(épico|epico)\s*[-–—:]\s*", "", t, flags=re.I)
    t = re.sub(r"^(Portal de [^-–—]+?|CertDox|SignDox)\s*[-–—]\s+(?=\S)", "", t)
    return t[:1].upper() + t[1:] if t else t


ROTULOS = [
    ("data", r"data e hora"), ("sistema", r"sistema impactado"), ("tipo", r"tipo de atualizacao"),
    ("tempo", r"tempo estimado"), ("descricao", r"descricao"), ("impacto", r"impacto no usuario"),
    ("acao", r"acao necessaria"), ("contato", r"contato"),
]


def separa_sistemas(sis):
    """'Portal de Registros e Portal de Certidões' -> ['Portal de Registros', 'Portal de Certidões']"""
    partes = [p.strip() for p in re.split(r"\s+e\s+|\s*,\s*|\s*/\s*|\s*\+\s*", sis) if p.strip()]
    return partes or ([sis] if sis else [])


def parse(texto):
    """Devolve um dict com os campos do aviso, ou None se nao for um aviso de atualizacao."""
    if "atualizacao de sistema" not in norm(texto):
        return None
    campos, atual, linhas = {}, None, []
    for bruta in texto.splitlines():
        linha = limpa(bruta)
        n = norm(linha)
        achou = None
        for chave, rot in ROTULOS:
            m = re.match(rf"^{rot}\s*:\s*(.*)$", n)
            if m:
                achou = (chave, linha[linha.index(":") + 1:].strip())
                break
        if achou:
            if atual:
                campos[atual] = "\n".join(l for l in linhas if l).strip()
            atual, linhas = achou[0], [achou[1]]
        elif atual:
            linhas.append(linha)
    if atual:
        campos[atual] = "\n".join(l for l in linhas if l).strip()
    cards = []
    for l in campos.get("descricao", "").splitlines():
        m = CARD.match(l)
        if m:
            cards.append({"key": m.group(1), "t": titulo_card(m.group(2))})
    d = re.search(r"(\d{2}/\d{2}/\d{4})", campos.get("data", ""))
    if not (cards and d):
        return None
    return {
        "sis": (campos.get("sistema") or "").strip(),
        "sistemas": separa_sistemas((campos.get("sistema") or "").strip()),
        "ver": (campos.get("tipo") or "Atualização").strip(),
        "data": d.group(1),
        "cards": cards,
        "impacto": campos.get("impacto", "").strip(),
        "acao": campos.get("acao", "").strip(),
    }


def redige(av):
    """Titulo e resumo sem IA (usa o texto do aviso)."""
    cards = av["cards"]
    t = " + ".join(c["t"] for c in cards)
    juntou = len(cards) > 1 and len(t) <= 90
    if len(cards) > 1 and not juntou:
        t = f"{len(cards)} itens liberados"
    partes = []
    if len(cards) > 1 and not juntou:
        partes.append(" · ".join(c["t"] for c in cards) + ".")
    imp, acao = av["impacto"], av["acao"]
    if imp:
        partes.append(imp.rstrip(".") + ".")
    if acao:
        if norm(acao).startswith("nenhuma"):
            partes.append(acao.rstrip(".") + ".")
        else:
            partes.append("Ação necessária: " + acao[:1].lower() + acao[1:].rstrip(".") + ".")
    return t, " ".join(partes) or "Atualização liberada em produção."


def redige_ia(av):
    chave = os.environ.get("ANTHROPIC_API_KEY")
    if not chave:
        return None
    prompt = (
        "Escreva, em português, para o time de Operações da CertDox, uma novidade curta sobre uma liberação em produção. "
        "Responda só com JSON {\"t\": titulo de até 70 caracteres, \"d\": resumo de 1 a 2 frases simples, sem jargão técnico}. "
        "Use só os fatos abaixo, sem inventar nada.\n\n"
        f"Sistema: {av['sis']}\nTipo: {av['ver']}\nCards: " + "; ".join(f"{c['key']} - {c['t']}" for c in av["cards"]) +
        f"\nImpacto no usuário: {av['impacto']}\nAção necessária: {av['acao']}"
    )
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps({"model": "claude-sonnet-5-5", "max_tokens": 400, "messages": [{"role": "user", "content": prompt}]}).encode(),
        headers={"x-api-key": chave, "anthropic-version": "2023-06-01", "content-type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            txt = json.load(r)["content"][0]["text"]
        j = json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
        return j["t"].strip(), j["d"].strip()
    except Exception as e:  # sem IA, segue com o texto do aviso
        print("IA indisponivel, usando o texto do aviso:", e, file=sys.stderr)
        return None


def le_js(caminho, prefixo, vazio):
    if not caminho.exists():
        return vazio
    s = caminho.read_text(encoding="utf-8")
    m = re.search(re.escape(prefixo) + r"\s*=\s*(.*?);\s*$", s, re.S)
    return json.loads(m.group(1)) if m else vazio


def grava_js(caminho, prefixo, dados, cabecalho):
    caminho.write_text(cabecalho + f"{prefixo}=" + json.dumps(dados, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")


def adiciona(av, msg_id, novidades, formularios):
    if any(n.get("id") == msg_id for n in novidades if msg_id):
        return False
    t, d = redige_ia(av) or redige(av)
    novidades.insert(0, {"id": msg_id, "sis": av["sis"], "sistemas": av["sistemas"], "ver": av["ver"], "data": av["data"], "pub": "time",
                         "t": t, "d": d, "cards": av["cards"]})
    for c in av["cards"]:
        formularios.setdefault(c["key"], "")
    NOVAS.append({"sis": av["sis"], "ver": av["ver"], "data": av["data"], "t": t, "d": d, "cards": av["cards"]})
    return True


def discord(token, canal, depois):
    url = f"https://discord.com/api/v10/channels/{canal}/messages?limit=" + ("100&after=" + depois if depois else "20")
    req = urllib.request.Request(url, headers={"Authorization": f"Bot {token}", "User-Agent": "CentralInterna (gmud, 1.0)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        msgs = json.load(r)
    return sorted(msgs, key=lambda m: int(m["id"]))  # do mais antigo para o mais novo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arquivo", help="texto de um aviso, para teste local")
    a = ap.parse_args()
    novidades = le_js(NOV, "window.NOVIDADES", [])
    formularios = le_js(FORM, "window.FORMULARIOS", {})
    novas = 0
    if a.arquivo:
        av = parse(Path(a.arquivo).read_text(encoding="utf-8"))
        if not av:
            sys.exit("Texto nao reconhecido como aviso de atualizacao.")
        novas += adiciona(av, "teste-" + Path(a.arquivo).stem, novidades, formularios)
    else:
        token, canal = os.environ.get("DISCORD_BOT_TOKEN"), os.environ.get("DISCORD_CHANNEL_ID")
        if not (token and canal):
            sys.exit("Defina DISCORD_BOT_TOKEN e DISCORD_CHANNEL_ID.")
        ultimo = ESTADO.read_text().strip() if ESTADO.exists() else ""
        msgs = discord(token, canal, ultimo)
        hoje = datetime.now(FUSO).date()
        lidas = []
        for m in msgs:
            # so publica no dia seguinte ao comunicado: mensagens de hoje ficam para a proxima rotina
            dia = datetime.fromisoformat(m["timestamp"].replace("Z", "+00:00")).astimezone(FUSO).date()
            if dia >= hoje:
                break
            lidas.append(m)
            av = parse(m.get("content", ""))
            if av:
                novas += adiciona(av, m["id"], novidades, formularios)
        if lidas:
            ESTADO.parent.mkdir(exist_ok=True)
            ESTADO.write_text(lidas[-1]["id"] + "\n")
    grava_js(NOV, "window.NOVIDADES", novidades, "// Novidades da Central. Gerado por scripts/gmud_novidades.py; pode ser editado a mao.\n")
    grava_js(FORM, "window.FORMULARIOS", formularios, "// Link do formulario de homologacao de cada card (preencha ao revisar a novidade).\n")
    resumo = os.environ.get("NOVIDADES_RESUMO")
    if resumo and NOVAS:
        Path(resumo).write_text(json.dumps(NOVAS, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{novas} novidade(s) nova(s).")


if __name__ == "__main__":
    main()
