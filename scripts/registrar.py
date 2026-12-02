"""Registra a pesquisa do dia a partir de um JSON (formato descrito em PESQUISA.md).

Gera:
  diario/AAAA-MM-DD.md    texto completo (aparece no app)
  diario/AAAA-MM-DD.pdf   PDF com exemplos visuais de posts, stories e reels
  diario/ultimo.pdf       cópia do PDF mais recente (link fixo)
  diario/ultimo.txt       resumo pronto para o WhatsApp
  diario/index.json       índice usado pelo app

Uso: python scripts/registrar.py pesquisa.json [AAAA-MM-DD]
"""

import html
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIARIO = RAIZ / "diario"
INDICE = DIARIO / "index.json"
LINK_PDF = "https://rauluzumaki1123-prog.github.io/Ideias-marketing/diario/ultimo.pdf"

ICONE = {"Marmoraria": "🪨", "Construtora": "🏗️"}


# ---------------------------------------------------------------- Markdown
def gerar_markdown(p: dict) -> str:
    L = [f"_Tema do dia: {p.get('tema', '')}_", ""]
    for neg in ("Marmoraria", "Construtora"):
        ideias = [i for i in p.get("ideias", []) if i.get("negocio") == neg]
        if not ideias:
            continue
        L += [f"## {ICONE[neg]} Estratégias — {neg}"]
        for i in ideias:
            fonte = f" ([fonte]({i['fonte_url']}))" if i.get("fonte_url") else ""
            L += [f"### {i['titulo']}",
                  f"- **O que fazer:** {i['o_que_fazer']}",
                  f"- **Por que funciona:** {i['por_que_funciona']}{fonte}",
                  f"- **Custo / esforço:** {i.get('custo', '')}", ""]

    L += ["## 🎬 Reels e vídeos"]
    for r in p.get("reels", []):
        L += [f"### {r['titulo']} ({r['negocio']})",
              f"- **Gancho (primeiros 3s):** {r['gancho']}",
              f"- **Roteiro:** " + " → ".join(r.get("roteiro", [])),
              f"- **Texto na tela:** {r.get('texto_na_tela', '')}",
              f"- **Áudio:** {r.get('audio', '')} · **Duração:** {r.get('duracao', '')}",
              f"- **Legenda:** {r.get('legenda', '')}", ""]

    L += ["## 🖼️ Posts para o feed"]
    for f in p.get("feed", []):
        L += [f"### {f['titulo']} ({f['negocio']} · {f.get('formato', '')})"]
        for n, s in enumerate(f.get("slides", []), 1):
            L += [f"- **Slide {n}:** {s.get('titulo', '')} — {s.get('texto', '')}"]
        L += [f"- **Legenda:** {f.get('legenda', '')}",
              f"- **Hashtags:** {' '.join(f.get('hashtags', []))}", ""]

    L += ["## 📱 Stories"]
    for s in p.get("stories", []):
        L += [f"### {s['titulo']} ({s['negocio']})"]
        for n, t in enumerate(s.get("telas", []), 1):
            extra = f" _[{t['interacao']}]_" if t.get("interacao") else ""
            L += [f"- **Tela {n}:** {t.get('texto', '')}{extra}"]
        L += [""]

    if p.get("gancho_semana"):
        L += ["## 📅 Gancho da semana", p["gancho_semana"], ""]
    return "\n".join(L).strip() + "\n"


def titulos(p: dict) -> list:
    return [i["titulo"] for i in p.get("ideias", [])]


# ---------------------------------------------------------------- WhatsApp
def gerar_whatsapp(p: dict, data_br: str, tem_pdf: bool) -> str:
    """Texto completo para o WhatsApp (*negrito*, _itálico_) + link do PDF no final."""
    L = [f"Bom dia! ☀️ *Ideias de marketing de hoje ({data_br})*", f"_Tema: {p.get('tema', '')}_", ""]

    if p.get("ideias"):
        L += ["━━━━━━━━━━━━", "💡 *ESTRATÉGIAS*", ""]
        for i in p["ideias"]:
            L += [f"{ICONE.get(i['negocio'], '')} *{i['titulo']}* ({i['negocio']})",
                  f"• *O que fazer:* {i['o_que_fazer']}",
                  f"• *Por que funciona:* {i['por_que_funciona']}"]
            if i.get("fonte_url"):
                L += [f"• Fonte: {i['fonte_url']}"]
            L += [f"• Custo: {i.get('custo', '')}", ""]

    if p.get("reels"):
        L += ["━━━━━━━━━━━━", "🎬 *REELS / VÍDEOS*", ""]
        for r in p["reels"]:
            L += [f"{ICONE.get(r['negocio'], '')} *{r['titulo']}* ({r.get('duracao', '')})",
                  f"• *Gancho:* \"{r['gancho']}\"",
                  "• *Cenas:* " + " → ".join(r.get("roteiro", [])),
                  f"• *Texto na tela:* {r.get('texto_na_tela', '')}",
                  f"• *Áudio:* {r.get('audio', '')}",
                  f"• *Legenda:* {r.get('legenda', '')}", ""]

    if p.get("feed"):
        L += ["━━━━━━━━━━━━", "🖼️ *POSTS PARA O FEED*", ""]
        for f in p["feed"]:
            L += [f"{ICONE.get(f['negocio'], '')} *{f['titulo']}* ({f.get('formato', '')})"]
            for n, s in enumerate(f.get("slides", []), 1):
                L += [f"  {n}. {s.get('titulo', '')}" + (f" — {s['texto']}" if s.get("texto") else "")]
            L += [f"• *Legenda:* {f.get('legenda', '')}",
                  f"• {' '.join(f.get('hashtags', []))}", ""]

    if p.get("stories"):
        L += ["━━━━━━━━━━━━", "📱 *STORIES*", ""]
        for s in p["stories"]:
            L += [f"{ICONE.get(s['negocio'], '')} *{s['titulo']}*"]
            for n, tela in enumerate(s.get("telas", []), 1):
                extra = f" _[{tela['interacao']}]_" if tela.get("interacao") else ""
                L += [f"  Tela {n}: {tela.get('texto', '')}{extra}"]
            L += [""]

    if p.get("gancho_semana"):
        L += ["━━━━━━━━━━━━", "📅 *GANCHO DA SEMANA*", p["gancho_semana"], ""]
    if tem_pdf:
        L += ["━━━━━━━━━━━━", "📄 *PDF com os exemplos visuais de cada post, story e reel:*", LINK_PDF]
    return "\n".join(L).strip() + "\n"


# ---------------------------------------------------------------- PDF
def e(s) -> str:
    return html.escape(str(s or ""))


def cls(neg: str) -> str:
    return "marm" if neg == "Marmoraria" else "cons"


CSS = """
@page { size: A4; }
* { box-sizing: border-box; }
body { font-family: 'Inter', 'Helvetica Neue', Arial, sans-serif; color: #1f1d1a; margin: 0; font-size: 10.5pt; line-height: 1.45; }
h1 { font-size: 22pt; margin: 0; }
.capa { background: linear-gradient(135deg,#2b2622,#5b4636); color: #fff; border-radius: 14px; padding: 22px 24px; margin-bottom: 16px; }
.capa p { margin: 4px 0 0; opacity: .85; }
h2 { font-size: 15pt; margin: 22px 0 10px; padding-bottom: 4px; border-bottom: 2px solid #e4dfd7; break-after: avoid; }
.bloco { display: flex; gap: 16px; border: 1px solid #e4dfd7; border-radius: 12px; padding: 14px; margin-bottom: 12px; break-inside: avoid; }
.bloco .txt { flex: 1; }
.bloco h3 { margin: 0 0 6px; font-size: 12pt; }
.tag { display: inline-block; font-size: 8pt; font-weight: 600; padding: 2px 8px; border-radius: 99px; margin-right: 4px; }
.tag.marm { background: #f3e8dc; color: #7a4f25; } .tag.cons { background: #fde6d4; color: #b4501c; }
.bloco p, .bloco li { margin: 3px 0; } .bloco ol, .bloco ul { margin: 4px 0; padding-left: 18px; }
.rot { color: #6b665e; font-weight: 600; }
.leg { background: #f6f4f1; border-radius: 8px; padding: 8px 10px; margin-top: 6px; white-space: pre-wrap; font-size: 9.5pt; }
a { color: #8a5a2b; word-break: break-all; }

/* ---------- mockups ---------- */
.mock { flex: none; border-radius: 14px; overflow: hidden; position: relative; color: #fff; box-shadow: 0 2px 8px rgba(0,0,0,.18); }
.mock.marm { background:
   linear-gradient(115deg, transparent 40%, rgba(255,255,255,.18) 41% 42%, transparent 43%),
   linear-gradient(160deg, transparent 60%, rgba(255,255,255,.12) 61% 62%, transparent 63%),
   linear-gradient(135deg, #3b3430, #75604f 55%, #2e2824); }
.mock.cons { background:
   repeating-linear-gradient(45deg, rgba(255,255,255,.05) 0 10px, transparent 10px 20px),
   linear-gradient(150deg, #2d3436, #e17032 140%); }
.feed { width: 150px; height: 187px; padding: 14px; display: flex; flex-direction: column; justify-content: flex-end; }
.feed .t { font-size: 13pt; font-weight: 800; line-height: 1.15; text-shadow: 0 1px 3px rgba(0,0,0,.5); }
.feed .s { font-size: 8pt; opacity: .9; margin-top: 4px; }
.dots { position: absolute; bottom: 6px; left: 0; right: 0; text-align: center; font-size: 7pt; letter-spacing: 2px; opacity: .9; }
.badge { position: absolute; top: 8px; right: 8px; background: rgba(0,0,0,.45); border-radius: 99px; padding: 1px 7px; font-size: 7pt; }
.story, .reel { width: 120px; height: 213px; padding: 12px 10px; display: flex; flex-direction: column; justify-content: center; text-align: center; }
.story .bar { position: absolute; top: 6px; left: 8px; right: 8px; display: flex; gap: 3px; }
.story .bar i { flex: 1; height: 2px; background: rgba(255,255,255,.5); border-radius: 2px; }
.story .bar i:first-child { background: #fff; }
.story .t, .reel .t { font-size: 10.5pt; font-weight: 800; line-height: 1.2; text-shadow: 0 1px 3px rgba(0,0,0,.5); }
.sticker { background: #fff; color: #1f1d1a; border-radius: 8px; padding: 5px; font-size: 7.5pt; font-weight: 700; margin-top: 10px; }
.reel .play { position: absolute; top: 8px; left: 9px; font-size: 7.5pt; font-weight: 700; }
.reel .side { position: absolute; right: 7px; bottom: 30px; font-size: 9pt; line-height: 1.7; }
.reel .cap { position: absolute; left: 8px; right: 26px; bottom: 9px; font-size: 6.5pt; text-align: left; opacity: .9; }
.telas { display: flex; gap: 6px; margin-top: 8px; }
.telas .mini { width: 62px; height: 110px; border-radius: 8px; padding: 6px; font-size: 6.5pt; font-weight: 700; display: flex; align-items: center; justify-content: center; text-align: center; color: #fff; }
.rodape { margin-top: 18px; color: #6b665e; font-size: 8.5pt; text-align: center; }
"""


def gerar_html(p: dict, data_br: str) -> str:
    H = [f"<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><style>{CSS}</style></head><body>",
         f"<div class='capa'><h1>💡 Ideias de marketing — {e(data_br)}</h1>",
         f"<p>Marmoraria e construtora · Tema do dia: {e(p.get('tema'))}</p></div>"]

    H.append("<h2>💡 Estratégias que dão resultado</h2>")
    for i in p.get("ideias", []):
        fonte = f"<p class='rot'>Fonte: <a href='{e(i['fonte_url'])}'>{e(i['fonte_url'])}</a></p>" if i.get("fonte_url") else ""
        H.append(f"<div class='bloco'><div class='txt'><span class='tag {cls(i['negocio'])}'>{e(i['negocio'])}</span>"
                 f"<span class='tag {cls(i['negocio'])}'>Custo {e(i.get('custo'))}</span><h3>{e(i['titulo'])}</h3>"
                 f"<p><span class='rot'>O que fazer:</span> {e(i['o_que_fazer'])}</p>"
                 f"<p><span class='rot'>Por que funciona:</span> {e(i['por_que_funciona'])}</p>{fonte}</div></div>")

    H.append("<h2>🎬 Reels e vídeos</h2>")
    for r in p.get("reels", []):
        c = cls(r["negocio"])
        cenas = "".join(f"<li>{e(x)}</li>" for x in r.get("roteiro", []))
        H.append(f"<div class='bloco'><div class='mock reel {c}'><div class='play'>▶ Reels · {e(r.get('duracao'))}</div>"
                 f"<div class='t'>{e(r['gancho'])}</div><div class='side'>♥<br>💬<br>↗</div>"
                 f"<div class='cap'>♪ {e(r.get('audio'))}</div></div>"
                 f"<div class='txt'><span class='tag {c}'>{e(r['negocio'])}</span><h3>{e(r['titulo'])}</h3>"
                 f"<p><span class='rot'>Gancho (primeiros 3s):</span> {e(r['gancho'])}</p>"
                 f"<p class='rot'>Roteiro de cenas:</p><ol>{cenas}</ol>"
                 f"<p><span class='rot'>Texto na tela:</span> {e(r.get('texto_na_tela'))}</p>"
                 f"<p><span class='rot'>Áudio:</span> {e(r.get('audio'))}</p>"
                 f"<div class='leg'>{e(r.get('legenda'))}</div></div></div>")

    H.append("<h2>🖼️ Posts para o feed</h2>")
    for f in p.get("feed", []):
        c = cls(f["negocio"])
        slides = f.get("slides", []) or [{"titulo": f["titulo"], "texto": ""}]
        s0 = slides[0]
        dots = " ".join("●" if n == 0 else "○" for n in range(len(slides))) if len(slides) > 1 else ""
        badge = f"<div class='badge'>1/{len(slides)}</div>" if len(slides) > 1 else ""
        lista = "".join(f"<li><b>{e(s.get('titulo'))}</b> — {e(s.get('texto'))}</li>" for s in slides)
        H.append(f"<div class='bloco'><div class='mock feed {c}'>{badge}<div class='t'>{e(s0.get('titulo'))}</div>"
                 f"<div class='s'>{e(s0.get('texto'))[:90]}</div><div class='dots'>{dots}</div></div>"
                 f"<div class='txt'><span class='tag {c}'>{e(f['negocio'])}</span><span class='tag {c}'>{e(f.get('formato'))}</span>"
                 f"<h3>{e(f['titulo'])}</h3><p class='rot'>Slides / imagem:</p><ol>{lista}</ol>"
                 f"<div class='leg'>{e(f.get('legenda'))}\n\n{e(' '.join(f.get('hashtags', [])))}</div></div></div>")

    H.append("<h2>📱 Stories</h2>")
    for s in p.get("stories", []):
        c = cls(s["negocio"])
        telas = s.get("telas", [])
        t0 = telas[0] if telas else {"texto": s["titulo"]}
        stk = f"<div class='sticker'>{e(t0['interacao'])}</div>" if t0.get("interacao") else ""
        bar = "".join("<i></i>" for _ in telas) or "<i></i>"
        minis = "".join(f"<div class='mini mock {c}'>{e(t.get('texto'))[:60]}</div>" for t in telas[1:5])
        lista = "".join(f"<li>{e(t.get('texto'))}" + (f" <span class='rot'>[{e(t['interacao'])}]</span>" if t.get("interacao") else "") + "</li>" for t in telas)
        H.append(f"<div class='bloco'><div class='mock story {c}'><div class='bar'>{bar}</div><div class='t'>{e(t0.get('texto'))}</div>{stk}</div>"
                 f"<div class='txt'><span class='tag {c}'>{e(s['negocio'])}</span><h3>{e(s['titulo'])}</h3>"
                 f"<p class='rot'>Sequência de telas:</p><ol>{lista}</ol><div class='telas'>{minis}</div></div></div>")

    if p.get("gancho_semana"):
        H.append(f"<h2>📅 Gancho da semana</h2><div class='bloco'><div class='txt'>{e(p['gancho_semana'])}</div></div>")
    H.append("<div class='rodape'>Os desenhos são exemplos de layout — use fotos e vídeos reais das suas obras.</div></body></html>")
    return "".join(H)


def gerar_pdf(p: dict, data_br: str, destino: Path) -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        arq = Path(tmp) / "pesquisa.html"
        arq.write_text(gerar_html(p, data_br), encoding="utf-8")
        try:
            subprocess.run(["node", str(RAIZ / "scripts" / "pdf.js"), str(arq), str(destino)], check=True, timeout=120)
            return True
        except Exception as erro:  # sem navegador: segue sem PDF
            print(f"Aviso: PDF não gerado ({erro})", file=sys.stderr)
            return False


def registrar_markdown(texto: str, data: str, data_br: str) -> None:
    """Compatibilidade com o formato antigo (Markdown com títulos ###)."""
    import re
    texto = re.sub(r"^# .*\n+", "", texto)
    (DIARIO / f"{data}.md").write_text(f"# Ideias de marketing — {data_br}\n\n{texto}\n", encoding="utf-8")
    zap = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r"\1: \2", texto)
    zap = re.sub(r"\*\*(.+?)\*\*", r"*\1*", zap)
    zap = re.sub(r"^##\s+(.+)$", lambda m: f"\n*{m.group(1).upper()}*", zap, flags=re.M)
    zap = re.sub(r"^###\s+(.+)$", r"\n💡 *\1*", zap, flags=re.M)
    zap = re.sub(r"^\s*[-*]\s+", "• ", zap, flags=re.M)
    zap = re.sub(r"\n{3,}", "\n\n", zap).strip()
    (DIARIO / "ultimo.txt").write_text(f"Bom dia! ☀️ Ideias de marketing de hoje ({data_br[:5]}):\n\n{zap}\n", encoding="utf-8")
    indice = json.loads(INDICE.read_text(encoding="utf-8")) if INDICE.exists() else []
    indice = [i for i in indice if i["data"] != data]
    tit = [x.strip() for x in re.findall(r"^###\s+(.+)$", texto, flags=re.M)]
    indice.insert(0, {"data": data, "arquivo": f"diario/{data}.md", "titulos": tit})
    INDICE.write_text(json.dumps(indice, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Registrado {data} no formato antigo (Markdown): {len(tit)} ideias, PDF=não. Use o formato JSON de PESQUISA.md para ter o PDF.")


# ---------------------------------------------------------------- main
def main() -> None:
    bruto = Path(sys.argv[1]).read_text(encoding="utf-8").strip()
    data = sys.argv[2] if len(sys.argv) > 2 else datetime.now(timezone(timedelta(hours=-3))).strftime("%Y-%m-%d")
    a, m, d = data.split("-")
    data_br = f"{d}/{m}/{a}"
    try:
        p = json.loads(bruto)
    except json.JSONDecodeError:
        registrar_markdown(bruto, data, data_br)  # formato antigo: segue sem PDF
        return

    (DIARIO / f"{data}.md").write_text(f"# Ideias de marketing — {data_br}\n\n{gerar_markdown(p)}", encoding="utf-8")
    pdf = DIARIO / f"{data}.pdf"
    tem_pdf = gerar_pdf(p, data_br, pdf)
    if tem_pdf:
        shutil.copyfile(pdf, DIARIO / "ultimo.pdf")
    (DIARIO / "ultimo.txt").write_text(gerar_whatsapp(p, f"{d}/{m}", tem_pdf), encoding="utf-8")

    indice = json.loads(INDICE.read_text(encoding="utf-8")) if INDICE.exists() else []
    indice = [i for i in indice if i["data"] != data]
    item = {"data": data, "arquivo": f"diario/{data}.md", "titulos": titulos(p)}
    if tem_pdf:
        item["pdf"] = f"diario/{data}.pdf"
    indice.insert(0, item)
    INDICE.write_text(json.dumps(indice, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Registrado {data}: {len(p.get('ideias', []))} estratégias, {len(p.get('reels', []))} reels, "
          f"{len(p.get('feed', []))} posts, {len(p.get('stories', []))} stories, PDF={'sim' if tem_pdf else 'não'}.")


if __name__ == "__main__":
    main()
