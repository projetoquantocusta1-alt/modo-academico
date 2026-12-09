#!/usr/bin/env python3
"""Atualiza a foto dos dados usada pelo Modo Acadêmico (uso privado).

Lê os JSON públicos do site (quantocustaum.com/dados/) e grava dados/dados.js,
arquivo que a página abre sem precisar de servidor nem de internet.

Uso:
    python3 atualizar.py                      # baixa do site
    python3 atualizar.py --pasta CAMINHO     # usa uma cópia local da pasta dados/ do hub
"""
import argparse
import datetime
import json
import pathlib
import urllib.request

BASE = "https://quantocustaum.com/dados/"
# Só o que a análise usa. Os CNPJs detalhados (dados/cnpj) ficam de fora por tamanho.
ARQUIVOS = {
    "estados": "estados.json",
    "totais": "totais_hub.json",
    "destaques": "destaques.json",
    "indice": "indice.json",
}
SAIDA = pathlib.Path(__file__).resolve().parent / "dados" / "dados.js"
SAIDA_FORN = pathlib.Path(__file__).resolve().parent / "dados" / "fornecedores.js"


def carregar(nome, pasta=None):
    if pasta:
        return json.loads((pasta / nome).read_text(encoding="utf-8"))
    req = urllib.request.Request(BASE + nome, headers={"User-Agent": "modo-academico-privado"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def carregar_cnpj(pasta=None):
    """Índice de fornecedores (dados/cnpj/XX.json, XX = 2 primeiros dígitos do CNPJ), juntado num dicionário."""
    juntos = {}
    if pasta:
        for arq in sorted((pasta / "cnpj").glob("*.json")):
            juntos.update(json.loads(arq.read_text(encoding="utf-8")))
        return juntos
    for i in range(100):
        try:
            juntos.update(carregar(f"cnpj/{i:02d}.json"))
        except Exception:  # noqa: BLE001 - faixa sem arquivo (não existe CNPJ com esse início)
            continue
    return juntos


URL_DEPUTADOS = "https://quantocustaum.com/quanto-custa-deputados/dados/"


def ler_deputados(caminho, pasta_dep=None):
    """Lê um arquivo da pasta dados/ do site de deputados (local ou pelo site)."""
    if pasta_dep:
        return json.loads((pasta_dep / caminho).read_text(encoding="utf-8"))
    req = urllib.request.Request(URL_DEPUTADOS + caminho, headers={"User-Agent": "modo-academico-privado"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def pagamentos(ano, pasta_dep=None):
    """Cada nota da cota parlamentar paga a uma empresa (CNPJ), com o deputado, a data e o documento.

    Formato de cada nota em notas/ID.json (mesmo do site de deputados):
      n = [mês·dia (ex.: 1116 = 16/11), valor em centavos, índice do fornecedor, índice da categoria, nº do documento, referência, situação]
    Só entram empresas (CNPJ de 14 dígitos). Pessoa física nunca entra.
    """
    resumo = ler_deputados(f"{ano}/resumo.json", pasta_dep)
    deputados = {str(d["id"]): [d["nome"], d["partido"], d["uf"]] for d in resumo["deputados"]}
    forn_idx, forn_nome, cats, notas = {}, {}, {}, []
    for dep_id in deputados:
        try:
            d = ler_deputados(f"{ano}/notas/{dep_id}.json", pasta_dep)
        except Exception:  # noqa: BLE001 - deputado sem arquivo de notas neste ano
            continue
        for n in d["n"]:
            cnpj, nome = d["f"][n[2]][0], d["f"][n[2]][1]
            if not (len(cnpj) == 14 and cnpj.isdigit()):
                continue
            if cnpj not in forn_idx:
                forn_idx[cnpj] = len(forn_idx)
                forn_nome[cnpj] = nome
            ci = cats.setdefault(d["c"][n[3]], len(cats))
            notas.append([forn_idx[cnpj], int(dep_id), n[0], n[1], ci, n[4], n[5]])
    return {
        "ano": ano,
        "deputados": deputados,
        "categorias": list(cats),
        "fornecedores": [[c, forn_nome[c]] for c in sorted(forn_idx, key=forn_idx.get)],
        "notas": notas,
    }


def gravar_js(caminho, nome_global, obj, cabecalho):
    caminho.parent.mkdir(exist_ok=True)
    caminho.write_text(
        f"/* {cabecalho} Não editar à mão. */\n"
        f"window.{nome_global} = " + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    print(f"Gravado: {caminho} ({caminho.stat().st_size / 1024:.0f} KB)")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pasta", type=pathlib.Path, help="pasta local com os JSON do hub")
    p.add_argument("--deputados", type=pathlib.Path, help="pasta docs/dados do repositório quanto-custa-deputados")
    p.add_argument("--anos", type=int, nargs="+", default=[2026], help="anos da cota parlamentar a incluir")
    a = p.parse_args()

    origem = str(a.pasta) if a.pasta else BASE
    agora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    dados = {chave: carregar(arq, a.pasta) for chave, arq in ARQUIVOS.items()}
    dados["gerado_em"] = agora
    dados["origem"] = origem
    gravar_js(SAIDA, "DADOS", dados, "Gerado por atualizar.py.")

    forn = {"gerado_em": agora, "origem": origem, "empresas": carregar_cnpj(a.pasta)}
    gravar_js(SAIDA_FORN, "FORNECEDORES", forn, "Gerado por atualizar.py (fornecedores).")

    for ano in a.anos:
        pg = pagamentos(ano, a.deputados)
        pg["gerado_em"] = agora
        gravar_js(SAIDA.parent / f"pagamentos_{ano}.js", f"PAGAMENTOS_{ano}", pg, f"Gerado por atualizar.py (cota parlamentar {ano}).")


if __name__ == "__main__":
    main()
