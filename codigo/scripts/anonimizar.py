"""Tira nomes de motoristas/condutores copiados dos editais (LGPD); as placas ficam, a minuta usa."""
import re
NOME = r"[A-ZÁÂÃÉÊÍÓÔÕÚÇ][A-Za-zÀ-ÿ'´`.]+"
CONECT = r"(?:d[aeo]s?|e)"
PAT = re.compile(r"(?P<pre>\b(?:MOTORISTA|Motorista|motorista|CONDUTOR|Condutor|condutor)S?\b\s*(?::|–|-)?\s*)(?P<nome>"+NOME+r"(?:\s+(?:"+CONECT+r"\s+)?"+NOME+r"){1,6})")
STOP = {"Rota","Rotas","Anexo","Anexos","Edital","Prefeitura","Município","Cartório","Juízo","Zona","Ônibus","ÔNIBUS","Placa","PLACA","Reserva","RESERVA","Veículo","VEÍCULO"}
def anon(t):
    def f(m):
        primeira = m.group("nome").split()[0]
        if primeira in STOP or primeira.upper() in {s.upper() for s in STOP}: return m.group(0)
        return m.group("pre") + "[nome omitido]"
    return PAT.sub(f, t)
