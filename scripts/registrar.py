"""Registra uma pesquisa do dia: salva diario/AAAA-MM-DD.md e atualiza diario/index.json.

Uso: python scripts/registrar.py caminho/do/texto.md [AAAA-MM-DD]
O texto deve usar '### ' nos títulos de cada ideia (são usados no resumo do WhatsApp).
"""

import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIARIO = RAIZ / "diario"
INDICE = DIARIO / "index.json"


def main() -> None:
    texto = Path(sys.argv[1]).read_text(encoding="utf-8").strip()
    data = sys.argv[2] if len(sys.argv) > 2 else datetime.now(timezone(timedelta(hours=-3))).strftime("%Y-%m-%d")
    a, m, d = data.split("-")
    texto = re.sub(r"^# .*\n+", "", texto)  # remove título próprio, se houver
    (DIARIO / f"{data}.md").write_text(f"# Ideias de marketing — {d}/{m}/{a}\n\n{texto}\n", encoding="utf-8")

    indice = json.loads(INDICE.read_text(encoding="utf-8")) if INDICE.exists() else []
    indice = [i for i in indice if i["data"] != data]
    titulos = [t.strip() for t in re.findall(r"^###\s+(.+)$", texto, flags=re.M)]
    indice.insert(0, {"data": data, "arquivo": f"diario/{data}.md", "titulos": titulos})
    INDICE.write_text(json.dumps(indice, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (DIARIO / "ultimo.txt").write_text(para_whatsapp(texto, f"{d}/{m}"), encoding="utf-8")
    print(f"Registrado diario/{data}.md com {len(titulos)} ideias.")


def para_whatsapp(texto: str, data_br: str) -> str:
    """Converte o Markdown para a formatação do WhatsApp (*negrito*)."""
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r"\1: \2", texto)  # links
    t = re.sub(r"\*\*(.+?)\*\*", r"*\1*", t)                              # negrito
    t = re.sub(r"^##\s+(.+)$", lambda m: f"\n*{m.group(1).upper()}*", t, flags=re.M)
    t = re.sub(r"^###\s+(.+)$", r"\n💡 *\1*", t, flags=re.M)
    t = re.sub(r"^\s*[-*]\s+", "• ", t, flags=re.M)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    return f"Bom dia! ☀️ Ideias de marketing de hoje ({data_br}):\n\n{t}\n"


if __name__ == "__main__":
    main()
