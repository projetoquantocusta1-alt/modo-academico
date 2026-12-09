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


def carregar(nome, pasta=None):
    if pasta:
        return json.loads((pasta / nome).read_text(encoding="utf-8"))
    req = urllib.request.Request(BASE + nome, headers={"User-Agent": "modo-academico-privado"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pasta", type=pathlib.Path, help="pasta local com os JSON do hub")
    a = p.parse_args()

    dados = {chave: carregar(arq, a.pasta) for chave, arq in ARQUIVOS.items()}
    dados["gerado_em"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    dados["origem"] = str(a.pasta) if a.pasta else BASE

    SAIDA.parent.mkdir(exist_ok=True)
    SAIDA.write_text(
        "/* Gerado por atualizar.py. Não editar à mão. */\n"
        "window.DADOS = " + json.dumps(dados, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    print(f"Gravado: {SAIDA} ({SAIDA.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
