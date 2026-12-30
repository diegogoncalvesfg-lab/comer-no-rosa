#!/usr/bin/env python3
"""Onde comer e serviços no Rosa: gera _site/ a partir de comer.json e modelo.html
(index.html, ícones, manifesto e sw.js para uso sem internet).

Não busca nada na internet: a página só muda quando comer.json ou modelo.html mudam.

Uso:
  python3 build.py                 # gera _site/
  PREVIA=1 python3 build.py        # inclui os itens marcados "conferir" (só para revisão)
Só usa a biblioteca padrão do Python.
"""
import argparse, json, os, re, shutil, sys
from datetime import datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
FUSO = timezone(timedelta(hours=-3))  # Brasília
ESTATICOS = ("cormorant-600.woff2", "icone-192.png", "icone-512.png", "previa-comer.png")
PREVIA = os.environ.get("PREVIA") == "1"
TIPOS = {"saude", "farm", "merc", "carro", "chave"}


def validar(tab):
    """Confere o comer.json antes de gerar a página e explica, em português, o que corrigir."""
    erros = []
    secoes = {s[0] for s in tab.get("secoes", [])}
    regioes = {r[0] for r in tab.get("regioes", [])}
    ids = set()
    for c in tab.get("comer", []):
        nome = c.get("nome") or c.get("id") or "?"
        if c.get("id") in ids:
            erros.append(f"Onde comer, {nome}: o id '{c.get('id')}' está repetido.")
        ids.add(c.get("id"))
        if c.get("preco") not in (None, 1, 2, 3):
            erros.append(f"Onde comer, {nome}: 'preco' precisa ser 1, 2, 3 ou null (sem preço).")
        if c.get("secao") not in secoes:
            erros.append(f"Onde comer, {nome}: a seção '{c.get('secao')}' não existe em 'secoes'.")
        if c.get("regiao") and c["regiao"] not in regioes:
            erros.append(f"Onde comer, {nome}: a região '{c['regiao']}' não existe em 'regioes'.")
    nos_grupos = {x for g in tab.get("grupos", []) for x in g[3]}
    for s_ in secoes - nos_grupos:
        if any(c.get("secao") == s_ for c in tab.get("comer", [])):
            erros.append(f"Onde comer: a seção '{s_}' não está em nenhuma faixa de 'grupos'.")
    for u in tab.get("utilidades", []):
        if u.get("tipo") not in TIPOS:
            erros.append(f"Serviços, {u.get('id')}: 'tipo' precisa ser um destes: {', '.join(sorted(TIPOS))}.")
        if u.get("preco") not in (None, 1, 2, 3):
            erros.append(f"Serviços, {u.get('id')}: 'preco' precisa ser 1, 2, 3 ou null (sem preço).")
    # o site é público: telefone nunca entra
    texto = json.dumps(tab, ensure_ascii=False)
    if re.search(r'"(whatsapp|telefone|fone|celular)"', texto, re.I) or \
       re.search(r"(?<!\d)(\+?55[\s-]?)?\(?\d{2}\)?[\s-]?9?\d{4}[\s-]?\d{4}(?!\d)", texto):
        erros.append("Há um telefone no arquivo. O site é público: tire o número antes de salvar.")
    if erros:
        sys.exit("comer.json tem erros; a página NÃO foi atualizada:\n- " + "\n- ".join(erros))


def publico(x):
    """Tira as notas internas (campos que começam com _)."""
    return {k: v for k, v in x.items() if not k.startswith("_")}


def dados_cliente(tab):
    d = {"comer": [publico(c) for c in tab.get("comer", [])], "grupos": tab.get("grupos", []),
         "regioes": tab.get("regioes", []), "revisado": tab.get("comer_revisado"),
         # serviço marcado "conferir" só aparece na prévia (PREVIA=1), nunca no site
         "util": [publico(u) for u in tab.get("utilidades", []) if PREVIA or not u.get("conferir")]}
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def endereco():
    """Endereço público do site, para a prévia do link (WhatsApp etc.)."""
    repo = os.environ.get("GITHUB_REPOSITORY", "diegogoncalvesfg-lab/comer-no-rosa")
    dono, nome = repo.split("/", 1)
    return f"https://{dono.lower()}.github.io/{nome}/"


SW = """// gerado pelo build.py: guarda a página no celular para abrir sem internet
const V = "comer-%s";
const ARQS = ["./", "cormorant-600.woff2", "icone-192.png"];
self.addEventListener("install", e => { self.skipWaiting(); e.waitUntil(caches.open(V).then(c => c.addAll(ARQS))); });
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(ks =>
  Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET" || new URL(r.url).origin !== location.origin) return;
  if (r.mode === "navigate") {  // página: tenta a mais nova; sem sinal, usa a guardada
    e.respondWith(fetch(r).then(res => { const cp = res.clone(); caches.open(V).then(c => c.put("./", cp)); return res; })
      .catch(() => caches.match("./")));
  } else {
    e.respondWith(caches.match(r).then(x => x || fetch(r)));
  }
});
"""

MANIFESTO = {
    "name": "Onde comer e serviços no Rosa · Chalés Caramelo do Rosa", "short_name": "Comer no Rosa",
    "start_url": "./", "scope": "./", "display": "standalone",
    "background_color": "#f5eedd", "theme_color": "#f5eedd", "lang": "pt-BR",
    "icons": [{"src": "icone-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "icone-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=os.path.join(AQUI, "_site"))
    a = ap.parse_args()
    try:
        with open(os.path.join(AQUI, "comer.json"), encoding="utf-8") as f:
            tab = json.load(f)
    except json.JSONDecodeError as e:
        sys.exit(f"comer.json não abre: erro na linha {e.lineno}, coluna {e.colno} ({e.msg}). "
                 "Confira vírgulas, aspas e colchetes perto dali. A página NÃO foi atualizada.")
    validar(tab)
    with open(os.path.join(AQUI, "modelo.html"), encoding="utf-8") as f:
        pagina = f.read().replace("{{DADOS}}", dados_cliente(tab)).replace("{{URL}}", endereco())
    if re.search(r"wa\.me/|api\.whatsapp", pagina):
        sys.exit("A página teria um link de WhatsApp. O site é público: nada foi publicado.")
    os.makedirs(a.saida, exist_ok=True)
    with open(os.path.join(a.saida, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina)
    with open(os.path.join(a.saida, "sw.js"), "w", encoding="utf-8") as f:
        f.write(SW % datetime.now(FUSO).strftime("%Y%m%d%H%M"))
    with open(os.path.join(a.saida, "manifest.webmanifest"), "w", encoding="utf-8") as f:
        json.dump(MANIFESTO, f, ensure_ascii=False)
    for arq in ESTATICOS:
        if os.path.exists(os.path.join(AQUI, arq)):
            shutil.copy(os.path.join(AQUI, arq), a.saida)
    print(f"ok: {len(tab.get('comer', []))} lugares, {len(tab.get('utilidades', []))} serviços -> {a.saida}/index.html")


if __name__ == "__main__":
    sys.exit(main())
