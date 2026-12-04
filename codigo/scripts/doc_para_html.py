"""Converte o conteúdo de um relatório feito à mão no Claude Docs (XML exportado em outros/docs_manuais/<slug>.xml)
para relatorio.html, no mesmo formato dos relatórios automáticos, para virar a página "Ver relatório" do site.
O texto aprovado é mantido como está; o mapa embutido vira a imagem do mapa publicada no site.

Uso: /usr/bin/python3 scripts/doc_para_html.py <slug> <pasta do município>
"""
import html, os, re, sys
import xml.etree.ElementTree as ET

SLUG, PASTA = sys.argv[1], os.path.abspath(sys.argv[2])
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raiz = ET.fromstring(open(os.path.join(RAIZ, "outros", "docs_manuais", f"{SLUG}.xml")).read())
esc = lambda s: html.escape(s or "", quote=True)


def inline(el):
    out = []
    for c in el:
        if c.tag == "text":
            t = esc("".join(c.itertext()))
            for sub in c:
                if sub.tag == "bold": t = f"<strong>{t}</strong>"
                elif sub.tag == "italic": t = f"<em>{t}</em>"
                elif sub.tag == "link": t = f'<a href="{esc(sub.get("href"))}">{t}</a>'
            out.append(t)
        elif c.tag == "date":
            a, m, d = c.get("value").split("-"); out.append(f"{d}/{m}/{a}")
        elif c.tag == "dropdown":
            out.append(esc("".join(c.itertext())))
        # menção ao autor (mention) fica de fora, como nos relatórios automáticos
    return re.sub(r"^\s*·\s*|\s*·\s*$", "", "".join(out))


def bloco(el):
    if el.tag == "paragraph":
        h = el.get("heading")
        corpo = inline(el)
        if not corpo.strip(): return ""
        return f"<h{h}>{corpo}</h{h}>" if h else f"<p>{corpo}</p>"
    if el.tag == "list":
        tag = "ol" if el.get("kind") == "ordered" else "ul"
        return f"<{tag}>" + "".join("<li>" + "".join(inline(p) if p.tag == "paragraph" else bloco(p) for p in li) + "</li>" for li in el) + f"</{tag}>"
    if el.tag == "table":
        linhas = list(el)
        cab = "".join(f"<th>{' '.join(inline(p) for p in c)}</th>" for c in linhas[0])
        corpo = "".join("<tr>" + "".join(f"<td>{' '.join(inline(p) for p in c)}</td>" for c in r) + "</tr>" for r in linhas[1:])
        return f"<table><thead><tr>{cab}</tr></thead><tbody>{corpo}</tbody></table>"
    if el.tag == "blockquote":
        return "<blockquote>" + "".join(bloco(c) for c in el) + "</blockquote>"
    if el.tag == "embed":
        return (f'<figure><img src="../mapas/{SLUG}.png" alt="Mapa" style="width:100%;height:auto">'
                f'<figcaption>{esc(el.get("caption"))}</figcaption></figure>')
    if el.tag == "horizontalRule":
        return "<hr>"
    return ""


partes = [bloco(el) for el in raiz]
# a linha de data logo após o título vira <p class="data">, como nos automáticos
for i, p in enumerate(partes):
    if i and p.startswith("<p>") and re.fullmatch(r"<p>\d{2}/\d{2}/\d{4}</p>", p):
        partes[i] = p.replace("<p>", '<p class="data">', 1); break
titulo = re.sub(r"<[^>]+>", "", next(p for p in partes if p.startswith("<h1>")))
doc = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{titulo}</title></head><body>
{''.join(partes)}
</body></html>"""
saida = os.path.join(PASTA, "relatorio", "relatorio.html")
open(saida, "w").write(doc)
print(saida, len(doc))
