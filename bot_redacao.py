import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

FEEDS = [
    ("Brasil", "https://news.google.com/rss?hl=pt-BR&gl=BR&ceid=BR:pt-419"),
    ("Tecnologia", "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=pt-BR&gl=BR&ceid=BR:pt-419"),
    ("Economia", "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=pt-BR&gl=BR&ceid=BR:pt-419"),
    ("Esporte", "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=pt-BR&gl=BR&ceid=BR:pt-419"),
]

def limpar_texto(texto):
    texto = re.sub(r"<[^>]+>", "", texto or "")
    return re.sub(r"\s+", " ", texto).strip()

def buscar_feed(categoria, url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        xml_data = resp.read()

    root = ET.fromstring(xml_data)
    itens = []

    for item in root.findall(".//item")[:8]:
        titulo_raw = item.findtext("title") or ""
        link = limpar_texto(item.findtext("link") or "")
        pub_date = item.findtext("pubDate") or ""
        fonte_el = item.find("source")
        fonte = limpar_texto(fonte_el.text if fonte_el is not None else "Agência")

        if " - " in titulo_raw:
            partes = titulo_raw.rsplit(" - ", 1)
            titulo = limpar_texto(partes[0])
            fonte = limpar_texto(partes[1]) or fonte
        else:
            titulo = limpar_texto(titulo_raw)

        try:
            dt = parsedate_to_datetime(pub_date).astimezone(timezone.utc).isoformat()
        except Exception:
            dt = datetime.now(timezone.utc).isoformat()

        if titulo and link:
            itens.append({
                "titulo": titulo,
                "resumo": f"Cobertura em tempo real da editoria de {categoria} via {fonte}.",
                "categoria": categoria,
                "fonte": fonte,
                "link": link,
                "data": dt,
            })
    return itens

def main():
    todas = []
    vistos = set()

    for categoria, url in FEEDS:
        try:
            for noticia in buscar_feed(categoria, url):
                chave = noticia["titulo"].lower()
                if chave not in vistos:
                    vistos.add(chave)
                    todas.append(noticia)
        except Exception as e:
            print(f"Aviso em {categoria}: {e}")

    todas.sort(key=lambda x: x["data"], reverse=True)
    resultado = todas[:40]

    with open("noticias.json", "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)

    print(f"Salvas {len(resultado)} notícias em noticias.json")

if __name__ == "__main__":
    main()
