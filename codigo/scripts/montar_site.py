"""Monta o site estático (GitHub Pages) a partir dos relatórios prontos em zonas/*/*/relatorio/.

Uso: /usr/bin/python3 scripts/montar_site.py   (a partir da pasta do projeto)
Um município entra como "pronto" se a pasta relatorio/ tiver resumo.json, o PDF e o PNG do mapa
(minuta.txt opcional). Os demais municípios do estado (fontes/tse/municipios_tse.csv) aparecem como "em preparação".
Saída: site/index.html (escolha do estado), site/<uf>/index.html (municípios do estado),
       site/<uf>/<slug>/{index,minuta,relatorio}.html, site/<uf>/relatorios/, site/<uf>/mapas/
       e, para os links antigos do Ceará, site/<slug>/*.html redirecionando para site/ce/<slug>/.
"""
import sys, csv, glob, html, json, os, re, shutil, subprocess, unicodedata
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(RAIZ, "site")
ESTADOS = {"CE": "Ceará", "RN": "Rio Grande do Norte", "PB": "Paraíba", "PE": "Pernambuco", "AL": "Alagoas",
           "SE": "Sergipe", "BA": "Bahia", "PI": "Piauí", "MA": "Maranhão", "AP": "Amapá"}  # ordem da página inicial
ARTIGO = {"CE": "do", "RN": "do", "PB": "da", "PE": "de", "AL": "de", "SE": "de", "BA": "da", "PI": "do", "MA": "do", "AP": "do"}

esc = html.escape
num = lambda n: f"{n:,}".replace(",", ".")
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip("-")
data_br = lambda d: f"{d[8:]}/{d[5:7]}/{d[:4]}"

CSS = """
:root { --bg:#f7f7f5; --card:#fff; --tx:#1d1d1b; --tx2:#5c5c57; --bd:#e3e3de; --ac:#1f5fbf; --ac-tx:#fff; --ac-soft:#e8f0fc;
        --warn-bg:#fff4dc; --warn-tx:#6b4a00; --ok:#2e7d32; }
@media (prefers-color-scheme: dark) { :root { --bg:#141413; --card:#1f1f1d; --tx:#ecece8; --tx2:#a6a6a0; --bd:#33332f; --ac:#6ea0ff;
        --ac-tx:#0b1a33; --ac-soft:#1c2a44; --warn-bg:#3a2e12; --warn-tx:#f3d99a; --ok:#7bc67e; } }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--tx); font:16px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
main { max-width:1040px; margin:0 auto; padding:16px 16px 48px; }
a { color:var(--ac); }
.hero { background:var(--ac-soft); border-radius:14px; padding:22px 22px 18px; margin:8px 0 24px; }
.hero h1 { font-size:1.65rem; line-height:1.2; margin:0 0 8px; }
.hero p { margin:0 0 8px; max-width:760px; }
.hero .pequeno { color:var(--tx2); font-size:.9rem; }
h2 { font-size:1.25rem; margin:28px 0 10px; }
.passos { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px; margin:0 0 8px; padding:0; list-style:none; counter-reset:p; }
.passos li { background:var(--card); border:1px solid var(--bd); border-radius:10px; padding:12px; counter-increment:p; }
.passos li::before { content:counter(p); display:inline-flex; width:24px; height:24px; border-radius:50%; background:var(--ac); color:var(--ac-tx);
        align-items:center; justify-content:center; font-weight:700; font-size:.85rem; margin-bottom:6px; }
.passos b { display:block; }
.resultado { background:var(--card); border:1px solid var(--bd); border-radius:10px; padding:12px 14px; }
.busca { width:100%; font:inherit; padding:12px 14px; border:1px solid var(--bd); border-radius:10px; background:var(--card); color:var(--tx); margin-bottom:12px; }
.lista { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:10px; }
.mun { background:var(--card); border:1px solid var(--bd); border-radius:10px; padding:12px 14px; text-decoration:none; color:var(--tx); display:block; }
.mun.pronto { border-color:var(--ac); }
.mun strong { display:block; font-size:1.05rem; }
.mun span { color:var(--tx2); font-size:.85rem; }
.mun.pronto span.st { color:var(--ok); font-weight:600; }
.mun.prep { opacity:.6; }
.estado strong { font-size:1.3rem; } .lista.estados { margin-bottom:8px; }
.mun.bloqueado { cursor:not-allowed; border-style:dashed; background:repeating-linear-gradient(135deg, var(--card) 0 10px, var(--bg) 10px 20px); }
.mun.bloqueado strong { opacity:.7; } .mun.bloqueado span.st { color:var(--warn-tx); font-weight:600; }
.alerta { vertical-align:-2px; margin-right:2px; }
.mun.feito { cursor:default; border-style:dashed; } .mun.feito strong, .mun.feito > span { opacity:.6; }
.contador { color:var(--tx2); margin:0 0 10px; }
.filtro { display:flex; flex-wrap:wrap; gap:6px; margin:0 0 8px; padding:0; border:0; min-width:0; }
.filtro legend { font-size:.85rem; color:var(--tx2); margin-bottom:6px; padding:0; }
.filtro label { display:inline-flex; align-items:center; gap:6px; border:1px solid var(--bd); background:var(--card); border-radius:99px;
  padding:6px 12px; font-size:.88rem; cursor:pointer; user-select:none; }
.filtro input { accent-color:var(--ac); margin:0; }
.filtro label:has(input:checked) { border-color:var(--ac); background:var(--ac-soft); }
.filtro .n { color:var(--tx2); font-size:.8rem; }
.filtro-acoes { font-size:.85rem; margin:0 0 12px; color:var(--tx2); } .filtro-acoes a { cursor:pointer; margin-right:10px; }
.selecao { display:block; margin-top:4px; color:var(--ac); font-weight:600; font-size:.9rem; }
.card { background:var(--card); border:1px solid var(--bd); border-radius:12px; overflow:hidden; }
.card img { width:100%; display:block; background:#fff; }
.info { padding:18px 20px; }
dl { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:8px 16px; margin:0 0 12px; }
dt { color:var(--tx2); font-size:.85rem; } dd { margin:0; font-size:1.2rem; font-weight:600; } dd.forte { color:var(--ac); }
.selo { font-size:.75rem; font-weight:600; background:var(--warn-bg); color:var(--warn-tx); padding:2px 8px; border-radius:99px; vertical-align:middle; }
.anexo { background:var(--ac-soft); border-left:4px solid var(--ac); padding:10px 12px; border-radius:8px; font-size:.95rem; margin:0 0 12px; }
.anexo a { color:var(--ac); font-weight:600; }
.aviso { background:var(--warn-bg); color:var(--warn-tx); padding:8px 10px; border-radius:8px; font-size:.9rem; }
.botoes { display:flex; flex-wrap:wrap; gap:8px; margin:14px 0 6px; }
.botao { display:inline-block; background:var(--ac); color:var(--ac-tx); text-decoration:none; padding:10px 14px; border-radius:8px; font-weight:600; border:1px solid var(--ac); cursor:pointer; font:inherit; font-weight:600; }
.botao.sec { background:transparent; color:var(--ac); }
.voltar { display:inline-block; margin:4px 0 12px; }
.data { color:var(--tx2); font-size:.85rem; }
.oficio { background:#fff; color:#111; border:1px solid var(--bd); border-radius:8px; padding:36px 40px; max-width:780px; font:16px/1.6 Georgia, "Times New Roman", serif; }
.oficio p { margin:0 0 12px; } .oficio ol { margin:0 0 12px; padding-left:22px; } .oficio li { margin-bottom:4px; }
.abst, dd.abst, .mun span.abst { color:#c62828 !important; font-weight:600; }
@media (prefers-color-scheme: dark) { .abst, dd.abst, .mun span.abst { color:#ff7a7a !important; } }
.mun.prep { opacity:1; } .mun.prep strong, .mun.prep > span:first-of-type { opacity:.6; }
.urna { background:var(--bg); border:1px solid var(--bd); border-radius:10px; padding:10px 14px 4px; margin:0 0 12px; }
.urna dl { grid-template-columns:repeat(3,minmax(0,1fr)); margin-bottom:6px; } .urna small { font-size:.75rem; font-weight:400; color:var(--tx2); }
.legenda { padding:14px 20px 4px; border-top:1px solid var(--bd); border-bottom:1px solid var(--bd); }
.legenda p { margin:0 0 6px; } .legenda ul { list-style:none; padding:0; margin:0 0 10px; }
.legenda li { display:flex; gap:10px; align-items:baseline; margin:0 0 6px; }
.sim { flex:0 0 22px; display:inline-block; height:12px; position:relative; top:1px; }
.linha-verm { border-top:3px solid #d1453b; height:0; top:-3px; }
.linha-azul { border-top:3px dashed #2f6fd6; height:0; top:-3px; }
.relatorio-web { background:var(--card); border:1px solid var(--bd); border-radius:12px; padding:18px 20px; min-width:0; max-width:100%; overflow-wrap:break-word; }
.relatorio-web h1 { font-size:1.5rem; line-height:1.25; margin:0 0 4px; } .relatorio-web h2 { font-size:1.15rem; margin:22px 0 8px; }
.relatorio-web figure { margin:8px 0; } .relatorio-web svg { width:100%; height:auto; border-radius:8px; }
.relatorio-web figcaption, .relatorio-web .fontes { color:var(--tx2); font-size:.85rem; }
.relatorio-web blockquote { border-left:3px solid var(--bd); margin:10px 0; padding:2px 14px; }
.rolar { overflow-x:auto; } .relatorio-web table { border-collapse:collapse; width:100%; font-size:.9rem; min-width:520px; }
.relatorio-web th, .relatorio-web td { border-bottom:1px solid var(--bd); padding:5px 7px; text-align:left; vertical-align:top; }
.relatorio-web th { background:var(--bg); }
@media (max-width:600px) { .relatorio-web { padding:14px 12px; } }
.limite { border-top:1.5px dashed #1d1d1b; height:0; top:-3px; }
.tri { width:0; height:0; flex:0 0 0; margin:0 5px 0 6px; border-left:7px solid transparent; border-right:7px solid transparent; border-bottom:12px solid #3fa34d; }
.quad { flex:0 0 11px; height:11px; margin:0 6px 0 5px; background:var(--tx); }
.bola-azul, .bola-clara, .anel, .bola-cinza { flex:0 0 11px; height:11px; border-radius:50%; margin:0 6px 0 5px; }
.bola-azul { background:#2f6fd6; } .bola-clara { background:#2f6fd6; opacity:.45; } .anel { border:2px solid #2f6fd6; } .bola-cinza { background:#b9b9b2; flex-basis:7px; height:7px; margin:0 8px 0 7px; }
footer { color:var(--tx2); font-size:.85rem; border-top:1px solid var(--bd); padding-top:16px; margin-top:32px; }
@media (max-width:860px) { .passos { grid-template-columns:repeat(2,minmax(0,1fr)); } .lista { grid-template-columns:repeat(2,minmax(0,1fr)); } dl { grid-template-columns:repeat(2,minmax(0,1fr)); } }
@media (max-width:520px) { .lista { grid-template-columns:1fr; } .oficio { padding:20px 18px; } .hero h1 { font-size:1.35rem; } .hero { padding:18px 16px 14px; } }
/* celular: na página do município, primeiro os números e os botões, depois o mapa e a legenda */
@media (max-width:600px) { .card.mun-pag { display:flex; flex-direction:column; } .card.mun-pag > .info { order:-1; border-bottom:1px solid var(--bd); }
  .info { padding:16px 14px; } .legenda { padding:12px 14px 4px; } .botoes .botao { flex:1 1 auto; text-align:center; } }
.atalho { display:inline-block; margin-top:6px; }
@media print { body { background:#fff; } .nao-imprimir { display:none !important; } main { padding:0; } .oficio { border:0; padding:0; max-width:none; } }
"""

FONTES = ("Fontes: TRE e TSE (locais de votação), Diário da Justiça Eletrônico dos TREs (editais de rotas), IBGE – Localidades do Brasil 2022, "
          "OpenStreetMap (localidades e estradas) e OSRM (distâncias por estrada). Levantamento técnico e apartidário; os números devem ser "
          "confirmados com o Cartório Eleitoral de cada zona.")


# situações para o filtro (multi-seleção): código -> rótulo
SITUACOES = {"conf": "Rotas do edital, 2º turno confirmado", "naodiz": "Rotas do edital, sem dizer o turno",
             "t1": "Rotas só do 1º turno", "semdje": "Sem rotas no DJE (rotas sugeridas)", "disp": "Transporte dispensado",
             "prelim": "Versão preliminar", "semprop": "Nenhuma rota a propor", "capital": "Capital, fora do levantamento"}


def situacoes(m):
    """Códigos de situação de um município publicado (resumo.json)."""
    c = ["semdje" if m.get("sem_dje") else "disp" if m.get("sem_transporte") else "t1" if m.get("vale_2turno") == "1º TURNO"
         else "conf" if m.get("vale_2turno") == "SIM-expresso" else "naodiz"]
    if m.get("status") == "preliminar":
        c.append("prelim")
    if m.get("precisam", 1) == 0:
        c.append("semprop")
    return c


def filtro_html(contagem):
    """Caixas de seleção das situações, com a contagem de municípios de cada uma."""
    ops = "".join(f'<label><input type="checkbox" value="{k}"> {v} <span class="n">{contagem.get(k, 0)}</span></label>'
                  for k, v in SITUACOES.items() if contagem.get(k))
    return (f'<fieldset class="filtro nao-imprimir" id="filtro"><legend>Filtrar por situação (pode marcar várias):</legend>{ops}</fieldset>'
            '<p class="filtro-acoes nao-imprimir"><a onclick="filtroLimpar()">Limpar filtro</a><span id="nsel"></span></p>')


# filtra os cartões pelas situações marcadas (e pela busca), guarda a escolha na URL (?s=) e a leva do estado para os municípios;
# na página inicial, mostra em cada estado quantos municípios estão na seleção
FILTRO_JS = r"""<script>
function filtroSel(){return [...document.querySelectorAll('#filtro input:checked')].map(i=>i.value)}
function filtroAplicar(){
 const s=filtroSel(),u=new URL(location);s.length?u.searchParams.set('s',s.join(',')):u.searchParams.delete('s');history.replaceState(null,'',u);
 const b=document.querySelector('.busca'),q=b?b.value.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-'):'';
 const tem=e=>!s.length||s.some(c=>(e.dataset.s||'').split(' ').includes(c));let n=0;
 document.querySelectorAll('.lista:not(.estados) .mun').forEach(e=>{const ok=tem(e)&&(e.dataset.n||'').includes(q);e.style.display=ok?'':'none';n+=ok});
 document.querySelectorAll('.estado').forEach(e=>{const h=e.getAttribute('href').split('?')[0],c=JSON.parse(e.dataset.c||'[]');
  e.setAttribute('href',s.length?h+'?s='+s.join(','):h);const k=c.filter(x=>s.some(v=>x.split(' ').includes(v))).length;
  e.querySelector('.selecao').textContent=s.length?k+(k==1?' município':' municípios')+' na seleção':'';e.style.opacity=s.length&&!k?.5:1});
 const t=document.getElementById('nsel');if(t)t.textContent=(s.length||q)&&!document.querySelector('.estado')?' · '+n+(n==1?' município':' municípios')+' na seleção':''}
function filtroLimpar(){document.querySelectorAll('#filtro input').forEach(i=>i.checked=false);filtroAplicar()}
(function(){const s=(new URL(location).searchParams.get('s')||'').split(',');
 document.querySelectorAll('#filtro input').forEach(i=>{i.checked=s.includes(i.value);i.onchange=filtroAplicar});filtroAplicar()})();
</script>"""


def pagina(titulo, corpo, base=""):
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<style>{CSS}</style>
<script data-goatcounter="https://eleicoes-ce.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script><!-- contador de visitas (GoatCounter, sem cookies) -->
</head>
<body>
<main>
{corpo}
<footer>{FONTES}</footer>
</main>
</body>
</html>
"""


def anexo_propostas(pasta_rel, municipio=None):
    """Tabela 'Rotas propostas' do relatório (relatorio/propostas.html), como anexo da minuta."""
    f = os.path.join(pasta_rel, "propostas.html")
    if not os.path.exists(f) or not open(f).read().strip():
        return ""
    tit = f"Anexo – Rotas propostas – {esc(municipio)}" if municipio else "Anexo – Rotas propostas"
    est = ('<style>.anexo-prop table{border-collapse:collapse;width:100%}.anexo-prop th,.anexo-prop td{border:1px solid #8a8a85;'
           'padding:5px 7px;vertical-align:top;text-align:left}.anexo-prop th{background:#f0f0ec}</style>')
    return f'{est}<h3 style="margin-top:22px">{tit}</h3><div class="rolar anexo-prop">{open(f).read()}</div>'


def juiz_da_zona(ms):
    """Destinatário tirado das minutas municipais da zona (já com o nome do juiz quando o DJE traz)."""
    for m in ms:
        f = m.get("_minuta")
        if f and os.path.exists(f):
            r = re.search(r"\n(Ao|À) (Excelentíssim[oa] Senhor[a]?)\n\*\*([^\[\n][^\n]*)\*\*\n(Ju[ií]za? Eleitoral[^\n]*)", open(f).read())
            if r:
                return f"{r.group(1)} {r.group(2)}\n**{r.group(3)}**\n{r.group(4)}", ("Excelentíssima Senhora Juíza" if r.group(1) == "À" else "Excelentíssimo Senhor Juiz")
    return None, "Excelentíssimo Juízo"


def genero_prom(nome):
    if not nome:
        return None
    cache = json.load(open(os.path.join(RAIZ, "fontes", "contatos", "genero_nomes.json"))) if os.path.exists(os.path.join(RAIZ, "fontes", "contatos", "genero_nomes.json")) else {}
    k = re.sub(r"[^a-z]", "", __import__("unicodedata").normalize("NFKD", nome.split()[0]).encode("ascii", "ignore").decode().lower())
    if k not in cache:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from enviar_prefeitos import genero_nome
        return genero_nome(nome.split()[0])
    return cache[k]


PROMOTORES = json.load(open(os.path.join(RAIZ, "fontes", "contatos", "promotores.json"))) if os.path.exists(os.path.join(RAIZ, "fontes", "contatos", "promotores.json")) else {}


def minuta_promotor(UF, NOME_UF, z, ms, site):
    prom = PROMOTORES.get(f"{UF}-{z:03d}", {})
    sx = genero_prom(prom.get("nome"))
    cargo_prom = {"F": "Promotora", "M": "Promotor"}.get(sx, "Promotoria")
    dest, vocativo = juiz_da_zona(ms)
    dest = dest or f"Ao Excelentíssimo Juízo da {z}ª Zona Eleitoral"
    itens = "\n".join(f"{i}. **{m['municipio']}**: {m.get('precisam') or 0} localidades rurais sem transporte até o local de votação; "
                      f"proposta: {m.get('propostas', '').rstrip('.')}. Relatório: {site}/rel/{m['slug']}.html"
                      for i, m in enumerate(ms, 1))
    return f"""**MINISTÉRIO PÚBLICO ELEITORAL**
**Promotoria Eleitoral da {z}ª Zona Eleitoral – {NOME_UF}**

___/{UF}, ___ de outubro de 2026.

{dest}

**Assunto:** Requerimento de inclusão de rotas de transporte gratuito de eleitores da zona rural – 2º turno das Eleições Gerais 2026 (25/10).

{vocativo},

O MINISTÉRIO PÚBLICO ELEITORAL, por seu Promotor Eleitoral em exercício nesta Zona{(", " + prom["nome"]) if prom.get("nome") else ""}, no uso de suas atribuições (art. 127 da Constituição Federal e arts. 72 e 78 da Lei Complementar nº 75/1993), e com fundamento na Lei nº 6.091/1974, que assegura transporte gratuito aos eleitores da zona rural, vem requerer a Vossa Excelência a inclusão, no plano de transporte do 2º turno, das localidades rurais abaixo, hoje sem rota até o local de votação, conforme levantamento técnico georreferenciado anexo:

{itens}

Requer, ainda, que eventual pedido das Prefeituras no mesmo sentido seja apreciado em conjunto, e que as rotas propostas sejam acrescidas às já existentes, sem redução ou supressão de percursos.

Termos em que pede deferimento.

______________________________
{prom.get("nome") or ""}
{cargo_prom} Eleitoral da {z}ª Zona Eleitoral
{prom.get("email") or ""}"""


def minuta_html(txt):
    out, lista = [], []
    def fecha():
        if lista:
            out.append("<ol>" + "".join(f"<li>{x}</li>" for x in lista) + "</ol>"); lista.clear()
    for bloco in txt.strip().split("\n\n"):
        linhas = [re.sub(r"(https?://[^\s<]+[^\s<.,;)])", r'<a href="\1">\1</a>', re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(l)))
                  for l in bloco.split("\n")]
        if all(re.match(r"\d+\.\s", l) for l in linhas):
            lista.extend(re.sub(r"^\d+\.\s", "", l) for l in linhas)
            continue
        fecha()
        out.append("<p>" + "<br>".join(linhas) + "</p>")
    fecha()
    return "\n".join(out)


# triângulo amarelo de alerta: falta informação (o edital de rotas) e a publicação fica para depois
ALERTA = ('<svg class="alerta" viewBox="0 0 24 24" width="15" height="15" aria-label="Alerta"><path d="M12 2 1 21h22L12 2z" fill="#f2b705" '
          'stroke="#8a6500" stroke-width="1"/><path d="M12 9v5" stroke="#3b2a00" stroke-width="2.2" stroke-linecap="round"/>'
          '<circle cx="12" cy="17.3" r="1.3" fill="#3b2a00"/></svg>')
RESUMO, CODIGOS = {}, {}
TOKEN = open(os.path.join(RAIZ, "fontes", "contatos", "token_mpe.txt")).read().strip()  # endereço da área do MP
CARTORIOS = json.load(open(os.path.join(RAIZ, "fontes", "contatos", "cartorios.json")))
for UF, NOME_UF in ESTADOS.items():
    SITE_UF = os.path.join(SITE, UF.lower())
    shutil.rmtree(SITE_UF, ignore_errors=True)  # recria tudo: município que perdeu a condição de publicar sai do ar
    for sub in ("relatorios", "mapas"):
        os.makedirs(os.path.join(SITE_UF, sub), exist_ok=True)
    NOME_ART = f"{ARTIGO[UF]} {NOME_UF}"
    ORIGEM_LOCAIS = "Do TRE-CE e do TSE" if UF == "CE" else "Do TSE"
    TSE = {}
    for r in csv.DictReader(open(os.path.join(RAIZ, "fontes", "tse", "municipios_tse.csv"))):
        if r["uf"] == UF:
            TSE[slug(r["nome_municipio"])] = r["codigo_tse"]
    _res = os.path.join(RAIZ, "fontes", "tse", f"presidente_1t_2026_{UF.lower()}.json")
    RES = json.load(open(_res)) if os.path.exists(_res) else {}


    def resultado(nome):
        return RES.get(TSE.get(slug(nome), ""), None)


    def bloco_resultado(r):
        if not r:
            return ""
        return f"""
        <div class="urna">
          <p class="data" style="margin:0 0 6px">1º turno de 2026 – Presidente (fonte: TSE)</p>
          <dl>
            <div><dt>Lula</dt><dd>{num(r['lula'])} <small>({r['lula_pct']}%)</small></dd></div>
            <div><dt>Flávio Bolsonaro</dt><dd>{num(r['flavio'])} <small>({r['flavio_pct']}%)</small></dd></div>
            <div><dt>Abstenções</dt><dd class="abst">{num(r['abstencao'])} <small>({r['abstencao_pct']}% do eleitorado)</small></dd></div>
          </dl>
        </div>"""


    prontos, pendentes = {}, {}
    for rj in sorted(glob.glob(os.path.join(RAIZ, "zonas", f"{UF}-*", "*", "relatorio", "resumo.json"))):
        pasta = os.path.dirname(rj)
        m = json.load(open(rj))
        ej = os.path.join(os.path.dirname(os.path.dirname(pasta)), "edital", f"rotas_{m['slug']}.json")
        if os.path.exists(ej) and json.load(open(ej)).get("edital_pendente"):
            m["pendencia"] = json.load(open(ej)).get("pendencia", "Aguardando o edital de rotas")
            m["fora_escopo"] = json.load(open(ej)).get("fora_escopo")  # capital, área essencialmente urbana
            pendentes[m["slug"]] = m  # sem as rotas do edital a análise fica incompleta: não publica
            continue
        manual = UF == "CE" and m["slug"] in ("ubajara", "ibiapina", "tiangua")  # feitos à mão e aprovados (ver processar.py)
        if os.path.exists(ej) and os.path.getmtime(rj) < os.path.getmtime(ej) and not manual:
            print("relatório anterior ao edital, fora do site até reprocessar:", m["slug"])
            continue
        pdf = glob.glob(os.path.join(pasta, "Relatorio_*.pdf"))
        png = [p for p in glob.glob(os.path.join(pasta, "Mapa_*.png")) if not p.endswith("_web.png")]
        if not pdf or not png:
            print("incompleto, fora do site:", pasta)
            continue
        s = m["slug"]
        shutil.copy(pdf[0], os.path.join(SITE_UF, "relatorios", f"{s}.pdf"))
        web = png[0][:-4] + "_web.png"  # mapa com paleta de 256 cores (~65% menor), gerado uma vez por mapa novo
        if not os.path.exists(web) or os.path.getmtime(web) < os.path.getmtime(png[0]):
            r = subprocess.run(["/opt/homebrew/bin/magick", png[0], "-colors", "256", "PNG8:" + web], capture_output=True)
            if r.returncode:
                web = png[0]
        shutil.copy(web, os.path.join(SITE_UF, "mapas", f"{s}.png"))
        os.makedirs(os.path.join(SITE_UF, s), exist_ok=True)
        ver = str(int(max(os.path.getmtime(png[0]), os.path.getmtime(pdf[0]))))  # muda a cada novo mapa/PDF: o navegador não usa o antigo do cache
        # relatório em página HTML (o mesmo conteúdo do PDF), quando existe a versão gerada automaticamente
        rel_html = os.path.join(pasta, "relatorio.html")
        tem_rel = os.path.exists(rel_html)
        if tem_rel:
            corpo_rel = re.search(r"<body>(.*)</body>", open(rel_html).read(), re.S).group(1)
            corpo_rel = re.sub(r"<table>", '<div class="rolar"><table>', corpo_rel).replace("</table>", "</table></div>")
            corpo_rel = (f'<p class="nao-imprimir"><a class="voltar" href="./">← {esc(m["municipio"])}</a></p>'
                         f'<p class="botoes nao-imprimir"><a class="botao" href="../relatorios/{s}.pdf?v={ver}" download>Baixar em PDF</a>'
                         + (' <a class="botao sec" href="minuta.html">Minuta do ofício</a>' if os.path.exists(os.path.join(pasta, "minuta.txt")) and m.get("precisam", 1) > 0 else "")
                         + f'</p><article class="relatorio-web">{corpo_rel}</article>')
            open(os.path.join(SITE_UF, s, "relatorio.html"), "w").write(pagina(f"Relatório – {m['municipio']}", corpo_rel))
        bot_rel = '<a class="botao" href="relatorio.html">Ver relatório</a> ' if tem_rel else ""
        tem_minuta = os.path.exists(os.path.join(pasta, "minuta.txt")) and m.get("precisam", 1) > 0  # sem carência: não há o que pedir
        e = {k: esc(str(v)) for k, v in m.items()}
        selo = ' <span class="selo">Versão preliminar</span>' if m.get("status") == "preliminar" else ""
        aviso = f'<p class="aviso">{e["aviso"]}</p>' if m.get("aviso") and not m.get("sem_dje") else ""  # sem DJE: a nota_publica já explica
        if m.get("vale_2turno") == "NÃO DIZ":  # o ato tem rotas, mas não diz se valem para o 2º turno
            aviso += ('<p class="aviso">' + ALERTA + ' O edital de rotas não diz se vale para o 2º turno (25/10). '
                      'Confirme com o Cartório Eleitoral da zona se as rotas se mantêm.</p>')
        if m.get("nota_publica"):
            aviso += '<p class="aviso">' + ALERTA + ' ' + esc(m["nota_publica"]) + '</p>'
        bot_min = f'<a class="botao sec" href="minuta.html">Minuta do ofício</a>' if tem_minuta else ""
        corpo = f"""
    <a class="voltar nao-imprimir" href="../">← Todos os municípios</a>
    <article class="card mun-pag">
      <a href="../mapas/{s}.png?v={ver}"><img src="../mapas/{s}.png?v={ver}" alt="Mapa de {e['municipio']}: rotas do edital em vermelho, rotas propostas em azul tracejado, locais de votação em verde"></a>
      <div class="legenda">
        <p><strong>Como ler o mapa.</strong> Cada símbolo mostra uma informação:</p>
        <ul>
          <li><span class="sim linha-verm"></span><strong>Linha vermelha:</strong> o caminho que o ônibus da Justiça Eleitoral já faz, segundo o edital, desenhado pelas estradas.</li>
          <li><span class="sim linha-azul"></span><strong>Linha azul tracejada:</strong> rota nova, extensão ou parada extra que propomos ao Juiz Eleitoral, também pelas estradas.</li>
          <li><span class="sim tri"></span><strong>Triângulo verde:</strong> local de votação com suas seções. Quanto maior o triângulo, mais eleitores votam ali.</li>
          <li><span class="sim quad"></span><strong>Quadrado preto:</strong> a sede do município, onde fica o centro da cidade.</li>
          <li><span class="sim bola-azul"></span><strong>Ponto azul:</strong> comunidade distante do local de votação e a mais de 2 km do caminho de qualquer ônibus, ou seja, sem rota. O número ao lado é a distância, por estrada, até o local de votação mais próximo.</li>
          <li><span class="sim bola-clara"></span><strong>Ponto azul claro:</strong> comunidade distante, mas com o ônibus passando a 1–2 km. Basta uma parada extra ou um pequeno desvio.</li>
          <li><span class="sim anel"></span><strong>Anel azul:</strong> comunidade distante que já está no caminho de um ônibus (a até 1 km). Aparece em alguns mapas.</li>
          <li><span class="sim bola-cinza"></span><strong>Ponto cinza:</strong> outra comunidade rural, perto do local de votação ou já atendida.</li>
          <li><span class="sim limite"></span><strong>Linha preta tracejada:</strong> o limite do município, segundo o IBGE. Quando uma rota sai dele, o trecho passa pela estrada do município vizinho.</li>
        </ul>
      </div>
      <div class="info">
        <h1 style="margin:0;font-size:1.6rem">{e['municipio']}{selo}</h1>
        <p class="data" style="margin:2px 0 14px">{e['zona']} · {e['edital']}</p>
        <dl>
          <div><dt>Eleitores</dt><dd>{num(m['eleitores'])}</dd></div>
          <div><dt>Locais de votação</dt><dd>{m['locais']}</dd></div>
          <div><dt>Seções</dt><dd>{m['secoes']}</dd></div>
          <div><dt>Localidades que precisam de transporte</dt><dd class="forte">{m['precisam']}</dd></div>
        </dl>
        {bloco_resultado(resultado(m['municipio']))}
        <p>{e['destaque']}</p>
        <p><strong>Proposta:</strong> {e['propostas']}.</p>
        {aviso}
        <p class="botoes">{bot_rel}<a class="botao" href="../relatorios/{s}.pdf?v={ver}" download>Baixar relatório (PDF)</a> <a class="botao sec" href="../mapas/{s}.png?v={ver}">Ver mapa</a> {bot_min}</p>
        <p class="data">Atualizado em {data_br(m['atualizado'])}</p>
      </div>
    </article>"""
        open(os.path.join(SITE_UF, s, "index.html"), "w").write(pagina(f"{m['municipio']} – transporte de eleitores rurais", corpo))
        if tem_minuta:
            corpo_min = f"""
    <p class="nao-imprimir"><a class="voltar" href="./">← {e['municipio']}</a></p>
    <div class="nao-imprimir" style="margin:0 0 14px">
      <h1 style="font-size:1.4rem;margin:0 0 6px">Minuta do ofício – {e['municipio']}</h1>
      <p class="data" style="margin:0 0 10px">Modelo para a Prefeitura enviar ao Juiz Eleitoral. Preencha os campos com ___ e [ ], e peça à assessoria jurídica que revise antes de protocolar.</p>
      <div class="anexo"><strong>Importante: anexe o relatório ao ofício.</strong> É no relatório que estão as justificativas do pedido:
      o mapa com as rotas do edital e as propostas, as localidades sem transporte e as distâncias pelas estradas até o local de votação.
      Ele embasa a decisão do Juiz. <a href="../relatorios/{s}.pdf?v={ver}" download>Baixar o relatório (PDF) para anexar</a></div>
      <p class="botoes"><button class="botao" onclick="window.print()">Imprimir ou salvar em PDF</button>
      <button class="botao sec" onclick="navigator.clipboard.writeText(document.getElementById('oficio').innerText).then(()=>this.textContent='Texto copiado')">Copiar texto</button></p>
    </div>
    <div class="oficio" id="oficio">
    {minuta_html(open(os.path.join(pasta, 'minuta.txt')).read())}
    {anexo_propostas(pasta)}
    </div>"""
            open(os.path.join(SITE_UF, s, "minuta.html"), "w").write(pagina(f"Minuta do ofício – {m['municipio']}", corpo_min))
        m["_zona"] = int(rj.split(os.sep)[-4].split("-")[1])
        m["_minuta"] = os.path.join(pasta, "minuta.txt")  # zona da pasta zonas/<UF>-<nnn>/
        prontos[s] = m

    # todos os municípios do estado
    todos = []
    for r in csv.DictReader(open(os.path.join(RAIZ, "fontes", "tse", "municipios_tse.csv"))):
        if r["uf"] == UF:
            nome = r["nome_municipio"].title().replace(" Do ", " do ").replace(" Da ", " da ").replace(" De ", " de ").replace(" Dos ", " dos ").replace(" Das ", " das ")
            todos.append((slug(nome), nome))
    nomes_prontos = {m["slug"]: m for m in prontos.values()}
    for tse, nosso in {"agua-branca-do-amapari": "pedra-branca-do-amapari", "santarem": "joca-claudino", "sao-domingos-de-pombal": "sao-domingos"}.items():  # TSE grafa diferente do IBGE
        if nosso in nomes_prontos:
            nomes_prontos[tse] = nomes_prontos[nosso]  # pelo slug da pasta (o TSE grafa "Itapagé", o IBGE "Itapajé")
    # demais grafias diferentes entre TSE e IBGE (ex.: Quinjingue × Quijingue): casa o que sobrou pelo nome mais parecido
    import difflib
    sobra_tse = [s for s, _ in todos if s not in nomes_prontos and s not in pendentes]
    sobra_nossos = [s for s in list(nomes_prontos) if s not in {t for t, _ in todos}]
    for s in sobra_tse:
        par = difflib.get_close_matches(s, sobra_nossos, n=1, cutoff=0.75)
        if par:
            nomes_prontos[s] = nomes_prontos[par[0]]
            sobra_nossos.remove(par[0])
    itens, codigos = [], []
    for s, nome in sorted(todos, key=lambda x: (x[0] not in nomes_prontos, x[0] not in pendentes, x[0])):
        m = nomes_prontos.get(s)
        r = resultado(nome)
        ab = f'<span class="abst">{num(r["abstencao"])} abstenções ({r["abstencao_pct"]}%) no 1º turno</span>' if r else ""
        if not m and s in pendentes and pendentes[s].get("fora_escopo"):  # capital: fora do levantamento, sem alerta
            codigos.append("capital")
            itens.append(f'<div class="mun feito" aria-disabled="true" title="{esc(pendentes[s]["fora_escopo"])}" data-n="{esc(s)}" data-s="capital">'
                         f'<strong>{esc(pendentes[s]["municipio"])}</strong><span class="st">Fora do levantamento</span> · '
                         f'<span>capital, área essencialmente urbana</span><br>{ab}</div>')
        elif not m and s in pendentes:  # aguardando o edital de rotas: cartão travado, com alerta
            itens.append(f'<div class="mun bloqueado" aria-disabled="true" title="Falta a informação das rotas da Justiça Eleitoral para o 2º turno" data-n="{esc(s)}">'
                         f'<strong>{esc(pendentes[s]["municipio"])}</strong><span class="st">{ALERTA} {esc(pendentes[s]["pendencia"])}</span><br>{ab}</div>')
        elif m and m.get("precisam", 1) == 0:  # analisado, sem rota a propor (urbano ou sem localidade distante): cartão desabilitado
            codigos.append(" ".join(situacoes(m)))
            itens.append(f'<div class="mun feito" aria-disabled="true" data-n="{esc(s)}" data-s="{codigos[-1]}"><strong>{esc(m["municipio"])}</strong>'
                         f'<span class="st">Analisado</span> · <span>nenhuma rota a propor</span><br>{ab}</div>')
        elif m:
            st = ("Sem rotas no DJE: rotas sugeridas" if m.get("sem_dje") else
                  "Versão preliminar" if m.get("status") == "preliminar" else "Relatório pronto")
            codigos.append(" ".join(situacoes(m)))
            itens.append(f'<a class="mun pronto" href="{m["slug"]}/" data-n="{esc(s)}" data-s="{codigos[-1]}"><strong>{esc(m["municipio"])}</strong>'
                         f'<span class="st">{st}</span> · <span>{m["precisam"]} localidades precisam de transporte</span><br>{ab}</a>')
        else:
            itens.append(f'<div class="mun prep" data-n="{esc(s)}"><strong>{esc(nome)}</strong><span>Em preparação</span><br>{ab}</div>')

    _n0 = sum(1 for m in prontos.values() if m.get("precisam", 1) == 0)
    SEM_PROP = f" ({_n0} sem nenhuma rota a propor)" if _n0 else ""
    _np = sum(1 for t in todos if t[0] in pendentes and t[0] not in nomes_prontos and not pendentes[t[0]].get("fora_escopo"))
    _nf = sum(1 for t in todos if t[0] in pendentes and t[0] not in nomes_prontos and pendentes[t[0]].get("fora_escopo"))
    RESTO = (f" {ALERTA} {_np} aguardam a informação das rotas da Justiça Eleitoral para o 2º turno e serão publicados quando ela for incorporada." if _np else "") + \
            (" A capital fica fora do levantamento (área essencialmente urbana)." if _nf else "") + \
            (" Os demais estão em preparação." if len(prontos) + _np + _nf < len(todos) else "")
    corpo_index = f"""
    <section class="hero">
      <h1>Ninguém deve deixar de votar por morar longe</h1>
      <p>Em muitas comunidades rurais {NOME_ART}, o local de votação fica a dezenas de quilômetros e não passa ônibus. Quem mora lá acaba não votando.
      A lei já garante <strong>transporte gratuito</strong> para esses eleitores, organizado pela Justiça Eleitoral. Este levantamento mostra, município por município,
      <strong>quais comunidades ainda ficam de fora das rotas</strong>, para que a Prefeitura possa pedir ao Juiz Eleitoral a inclusão delas.</p>
      <p class="pequeno">Objetivo: reduzir a abstenção na zona rural. Trabalho técnico e apartidário, com dados públicos. Pela Lei nº 6.091/1974, só a Justiça Eleitoral
      organiza o transporte de eleitores no dia da eleição; a Prefeitura pode sugerir rotas e ceder veículos.</p>
      <a class="botao atalho nao-imprimir" href="#municipios">Encontre o seu município ↓</a>
    </section>

    <h2>Como o trabalho foi feito</h2>
    <p>Cruzamos quatro fontes públicas de informação:</p>
    <ol class="passos">
      <li><b>Locais de votação</b>{ORIGEM_LOCAIS}: onde cada eleitor vota, quantas seções e quantos eleitores há em cada local, e a posição exata de cada local no mapa.</li>
      <li><b>Rotas dos ônibus</b>Dos editais publicados no Diário da Justiça Eleitoral: o percurso de cada ônibus que a Justiça Eleitoral já definiu.</li>
      <li><b>Comunidades rurais</b>Do IBGE e do OpenStreetMap: onde ficam os sítios, povoados e distritos de cada município.</li>
      <li><b>Estradas</b>Do mapa de estradas: a distância real, por estrada, de cada comunidade até o local de votação e até o caminho do ônibus.</li>
    </ol>
    <p class="resultado"><strong>O resultado:</strong> a lista de comunidades que ficam longe do local de votação <em>e</em> longe do ônibus. Para elas,
    propomos rotas novas, extensões ou paradas extras, sempre acrescentando percurso, sem tirar nada das rotas que já existem.
    Cada município tem um relatório em PDF, um mapa e uma minuta de ofício pronta para a Prefeitura enviar ao Juiz Eleitoral.</p>

    <p><a class="voltar" href="../">← Escolher outro estado</a></p>
    <h2 id="municipios">Municípios {NOME_ART}</h2>
    <p class="contador">{len(prontos)} de {len(todos)} municípios {NOME_ART} publicados{SEM_PROP}.{RESTO}</p>
    <input class="busca nao-imprimir" type="search" placeholder="Buscar município..." aria-label="Buscar município"
     oninput="filtroAplicar()">
    {filtro_html(Counter(c for x in codigos for c in x.split()))}
    <div class="lista">
    {''.join(itens)}
    </div>
    {FILTRO_JS}
    """
    # uma página por zona eleitoral: o promotor e o cartório veem só os municípios da sua zona
    por_zona = {}
    for m in prontos.values():
        por_zona.setdefault(m["_zona"], []).append(m)
    lis_zonas, lis_mp = [], []
    for z, ms in sorted(por_zona.items()):
        ms.sort(key=lambda m: (-(m.get("precisam") or 0), m["municipio"]))
        tot = sum(m.get("precisam") or 0 for m in ms)
        def docs(m):
            sl = m["slug"]
            d = [f'<a href="../{sl}/relatorio.html">Relatório</a>'] if os.path.exists(os.path.join(SITE_UF, sl, "relatorio.html")) else []
            d.append(f'<a href="../relatorios/{sl}.pdf">PDF</a>')
            if os.path.exists(os.path.join(SITE_UF, sl, "minuta.html")):
                d.append(f'<a href="../{sl}/minuta.html">Minuta do ofício</a>')
            return " · ".join(d)
        linhas = "".join(f'<tr><td><a href="../{m["slug"]}/">{esc(m["municipio"])}</a></td>'
                         f'<td style="text-align:right">{m.get("precisam") or 0}</td><td>{docs(m)}</td></tr>' for m in ms)
        cart = CARTORIOS.get(f"{UF}-{z:03d}", {})
        email_cart = (f'<p>E-mail do cartório: <strong>{esc(cart["email"])}</strong>'
                      + (f' ou <strong>{esc(cart["alternativo"])}</strong>' if cart.get("alternativo") else "")
                      + ("" if cart.get("confirmado") else " (endereço deduzido do padrão do TRE; confirme antes de usar)") + "</p>") if cart.get("email") else ""
        corpo_z = f"""
    <a class="voltar nao-imprimir" href="../">← Todos os municípios {NOME_ART}</a>
    <h1 style="font-size:1.6rem">Cartório da {z}ª Zona Eleitoral – {NOME_UF}</h1>
    {email_cart}
    <p><strong>{tot} localidades rurais</strong> precisam de transporte nos {len(ms)} municípios desta zona.
    Cada município tem relatório (mapa, localidades, distâncias e rotas propostas) e minuta de ofício ao Juízo da zona.</p>
    <div class="rolar"><table><thead><tr><th>Município</th><th style="text-align:right">Localidades sem transporte</th><th>Documentos</th></tr></thead>
    <tbody>{linhas}</tbody></table></div>"""
        os.makedirs(os.path.join(SITE_UF, f"zona-{z:03d}"), exist_ok=True)
        # área do Ministério Público (endereço próprio): zona, minuta do promotor e relatórios sem a minuta da Prefeitura
        MPE = os.path.join(SITE_UF, f"mpe-{TOKEN}")
        os.makedirs(os.path.join(MPE, f"zona-{z:03d}"), exist_ok=True)
        os.makedirs(os.path.join(MPE, "rel"), exist_ok=True)
        for m in ms:
            src = os.path.join(os.path.dirname(m["_minuta"]), "relatorio.html")
            if os.path.exists(src):
                corpo_r = re.search(r"<body>(.*)</body>", open(src).read(), re.S).group(1)
                corpo_r = re.split(r"<h2>Base legal e minuta", corpo_r)[0]
                corpo_r = re.sub(r"<table>", '<div class="rolar"><table>', corpo_r).replace("</table>", "</table></div>")
                corpo_r = re.sub(r'src="[^"]*Mapa_[^"]*"', f'src="../../mapas/{m["slug"]}.png"', corpo_r)
                open(os.path.join(MPE, "rel", f"{m['slug']}.html"), "w").write(pagina(f"Relatório – {m['municipio']}",
                    f'<article class="relatorio-web">{corpo_r}</article>'))
        txt_p = minuta_promotor(UF, NOME_UF, z, ms, f"https://fabio1974.github.io/eleicoes/{UF.lower()}/mpe-{TOKEN}")
        corpo_p = f"""
    <p class="nao-imprimir"><a class="voltar" href="./">← {z}ª Zona Eleitoral</a></p>
    <div class="nao-imprimir" style="margin:0 0 14px">
      <h1 style="font-size:1.4rem;margin:0 0 6px">Minuta do Promotor Eleitoral – {z}ª Zona Eleitoral – {NOME_UF}</h1>
      <p class="data" style="margin:0 0 10px">Modelo de requerimento do Ministério Público Eleitoral ao Juízo da zona, com todos os municípios da zona.
      Anexe os relatórios dos municípios ao protocolar.</p>
      <p class="botoes"><button class="botao" onclick="window.print()">Imprimir ou salvar em PDF</button>
      <button class="botao sec" onclick="navigator.clipboard.writeText(document.getElementById('oficio').innerText).then(()=>this.textContent='Texto copiado')">Copiar texto</button></p>
    </div>
    <div class="oficio" id="oficio">
    {minuta_html(txt_p)}
    {"".join(anexo_propostas(os.path.dirname(m["_minuta"]), m["municipio"]) for m in ms)}
    </div>"""
        open(os.path.join(MPE, f"zona-{z:03d}", "minuta-promotor.html"), "w").write(pagina(f"Minuta do Promotor Eleitoral – {z}ª Zona – {NOME_UF}", corpo_p))
        linhas_mp = "".join(f'<tr><td>{esc(m["municipio"])}</td><td style="text-align:right">{m.get("precisam") or 0}</td>'
                            f'<td><a href="../rel/{m["slug"]}.html">Relatório</a> · <a href="../../mapas/{m["slug"]}.png">Mapa</a></td></tr>' for m in ms)
        corpo_mp = f"""
    <a class="voltar nao-imprimir" href="../">← Zonas eleitorais {NOME_ART}</a>
    <h1 style="font-size:1.6rem">{z}ª Zona Eleitoral – {NOME_UF}</h1>
    <p class="botoes nao-imprimir"><a class="botao" href="minuta-promotor.html">Minuta do Promotor Eleitoral ao Juízo (todos os municípios da zona)</a></p>
    {email_cart}
    <p><strong>{tot} localidades rurais</strong> precisam de transporte nos {len(ms)} municípios desta zona.
    Cada município tem relatório com mapa, localidades, distâncias e rotas propostas.</p>
    <div class="rolar"><table><thead><tr><th>Município</th><th style="text-align:right">Localidades sem transporte</th><th>Documentos</th></tr></thead>
    <tbody>{linhas_mp}</tbody></table></div>"""
        open(os.path.join(MPE, f"zona-{z:03d}", "index.html"), "w").write(pagina(f"{z}ª Zona Eleitoral – {NOME_UF}", corpo_mp))
        lis_mp.append(f'<a href="zona-{z:03d}/">{z}ª</a>')
        open(os.path.join(SITE_UF, f"zona-{z:03d}", "index.html"), "w").write(pagina(f"Cartório da {z}ª Zona Eleitoral – {NOME_UF}", corpo_z))
        lis_zonas.append(f'<a href="zona-{z:03d}/">{z}ª</a>')
    open(os.path.join(SITE_UF, f"mpe-{TOKEN}", "index.html"), "w").write(pagina(f"Zonas eleitorais – {NOME_UF}",
        f'<h1 style="font-size:1.6rem">Transporte de eleitores rurais – {NOME_UF}</h1><p>Área do Ministério Público Eleitoral: '
        f'uma página por zona, com a minuta do Promotor Eleitoral ao Juízo e os relatórios dos municípios.</p>'
        f'<p class="zonas-lista">{" · ".join(lis_mp)}</p>'))
    corpo_index = corpo_index.replace('<h2 id="municipios">',
        f'<h2 id="zonas">Por cartório eleitoral (zona)</h2><p class="zonas-lista">{" · ".join(lis_zonas)}</p>\n    <h2 id="municipios">', 1)
    open(os.path.join(SITE_UF, "index.html"), "w").write(pagina(f"Transporte de eleitores rurais – {NOME_UF}", corpo_index))
    CODIGOS[UF] = codigos
    RESUMO[UF] = (len(prontos), len(todos), sum(m["precisam"] for m in prontos.values()),
                  sum(1 for p in pendentes.values() if not p.get("fora_escopo")))
    print(f"site {UF}: {len(prontos)} municípios prontos de {len(todos)}")

# página inicial: escolha do estado
cards = "".join(
    f'<a class="mun pronto estado" href="{uf.lower()}/" data-c="{esc(json.dumps(CODIGOS[uf]))}"><strong>{esc(n)}</strong>'
    f'<span class="st">{RESUMO[uf][0]} de {RESUMO[uf][1]} municípios publicados</span><br>'
    f'<span>{num(RESUMO[uf][2])} localidades rurais precisam de transporte</span>'
    + (f'<br><span>{ALERTA} {RESUMO[uf][3]} aguardam o edital de rotas</span>' if RESUMO[uf][3] else "") + '<span class="selecao"></span></a>'
    for uf, n in ESTADOS.items() if uf in RESUMO)
corpo_raiz = f"""
<section class="hero">
  <h1>Ninguém deve deixar de votar por morar longe</h1>
  <p>Em muitas comunidades rurais, o local de votação fica a dezenas de quilômetros e não passa ônibus. Quem mora lá acaba não votando.
  A lei já garante <strong>transporte gratuito</strong> para esses eleitores, organizado pela Justiça Eleitoral. Este levantamento mostra, município por município,
  <strong>quais comunidades ainda ficam de fora das rotas</strong>, para que a Prefeitura possa pedir ao Juiz Eleitoral a inclusão delas.</p>
  <p class="pequeno">Objetivo: reduzir a abstenção na zona rural. Trabalho técnico e apartidário, com dados públicos. Pela Lei nº 6.091/1974, só a Justiça Eleitoral
  organiza o transporte de eleitores no dia da eleição; a Prefeitura pode sugerir rotas e ceder veículos.</p>
</section>
<h2>Escolha o estado</h2>
{filtro_html(Counter(c for v in CODIGOS.values() for x in v for c in x.split()))}
<div class="lista estados">{cards}</div>
{FILTRO_JS}
<h2>Como o trabalho foi feito</h2>
<ol class="passos">
  <li><b>Locais de votação</b>Do TSE (e do TRE-CE, no Ceará): onde cada eleitor vota, quantas seções e quantos eleitores há em cada local, e a posição exata de cada local no mapa.</li>
  <li><b>Rotas dos ônibus</b>Dos editais publicados no Diário da Justiça Eleitoral: o percurso de cada ônibus que a Justiça Eleitoral já definiu.</li>
  <li><b>Comunidades rurais</b>Do IBGE e do OpenStreetMap: onde ficam os sítios, povoados e distritos de cada município.</li>
  <li><b>Estradas</b>Do mapa de estradas: a distância real, por estrada, de cada comunidade até o local de votação e até o caminho do ônibus.</li>
</ol>
<p class="resultado"><strong>O resultado:</strong> a lista de comunidades que ficam longe do local de votação <em>e</em> longe do ônibus. Para elas,
propomos rotas novas, extensões ou paradas extras, sempre acrescentando percurso, sem tirar nada das rotas que já existem.
Cada município tem um relatório, um mapa e uma minuta de ofício pronta para a Prefeitura enviar ao Juiz Eleitoral.</p>
"""
open(os.path.join(SITE, "index.html"), "w").write(pagina("Transporte de eleitores rurais", corpo_raiz))

# links antigos do Ceará (site/<slug>/...) continuam valendo: redirecionam para site/ce/<slug>/...
REDIR = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={u}"><link rel="canonical" href="{u}"><title>Redirecionando…</title></head>
<body><p><a href="{u}">Abrir a página</a></p></body></html>"""
ce = os.path.join(SITE, "ce")
for d in os.listdir(SITE):  # redirecionamento antigo de município que deixou de ser publicado: sai
    if os.path.isdir(os.path.join(SITE, d)) and d not in (".git", "codigo", *[u.lower() for u in ESTADOS]) and not os.path.isdir(os.path.join(ce, d)):
        shutil.rmtree(os.path.join(SITE, d))
for d in sorted(os.listdir(ce)):
    if d in ("mapas", "relatorios") or not os.path.isdir(os.path.join(ce, d)):
        continue
    os.makedirs(os.path.join(SITE, d), exist_ok=True)
    for f in os.listdir(os.path.join(ce, d)):
        alvo = f"../ce/{d}/" + ("" if f == "index.html" else f)
        open(os.path.join(SITE, d, f), "w").write(REDIR.format(u=alvo))
open(os.path.join(SITE, ".nojekyll"), "w").write("")
print("site:", ", ".join(f"{uf} {v[0]}/{v[1]}" for uf, v in RESUMO.items()))


# A área do MP (mpe-<token>) continua fora dos buscadores; o resto do site é indexável.
for raiz, _, arqs in os.walk(SITE):
    if "/mpe-" not in raiz + "/":
        continue
    for a in arqs:
        if a.endswith(".html"):
            f = os.path.join(raiz, a)
            t = open(f).read()
            if 'name="robots"' not in t:
                open(f, "w").write(t.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex, nofollow">', 1))
