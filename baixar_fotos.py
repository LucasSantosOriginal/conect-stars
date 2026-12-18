
#!/usr/bin/env python3
"""
Baixa fotos dos atores do TMDB e gera fotos.json
para o jogo Connect Stars.

Requisitos:
- Python 3 instalado.
- Variável de ambiente TMDB_API_KEY configurada.

Execução no Windows:
    python .\baixar_fotos.py
"""

import os
import sys
import json
import base64
import time
import urllib.parse
import urllib.request
import urllib.error

# ============================================================
# CONFIGURAÇÃO
# ============================================================

KEY = os.environ.get("TMDB_API_KEY")

if not KEY:
    sys.exit(
        "ERRO: Defina a variável TMDB_API_KEY antes de executar."
    )

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PASTA_FOTOS = os.path.join(BASE_DIR, "fotos")
ARQUIVO_JSON = os.path.join(BASE_DIR, "fotos.json")

# ============================================================
# LISTA DE ATORES
# ============================================================

ATORES = [
    "Fernanda Montenegro",
    "Vinícius de Oliveira",
    "Marília Pêra",
    "Othon Bastos",
    "Fernanda Torres",
    "Selton Mello",
    "Maeve Jinkings",
    "Marjorie Estiano",
    "Matheus Nachtergaele",
    "Marco Nanini",
    "Lima Duarte",
    "Diogo Vilela",
    "Débora Falabella",
    "Virgínia Cavendish",
    "Bruno Garcia",
    "Alexandre Rodrigues",
    "Leandro Firmino",
    "Phellipe Haagensen",
    "Seu Jorge",
    "Alice Braga",
    "Douglas Silva",
    "Wagner Moura",
    "André Ramiro",
    "Caio Junqueira",
    "Milhem Cortaz",
    "Vera Fischer",
    "Carolina Dieckmann",
    "Reynaldo Gianecchini",
    "Tony Ramos",
    "Marieta Severo",
    "Murilo Benício",
    "Adriana Esteves",
    "Cauã Reymond",
    "Vera Holtz",
    "Marcos Caruso",
    "Alexandre Borges",
    "Marcos Palmeira",
    "Alanis Guillen",
    "Jesuíta Barbosa",
    "Juliana Paes",
    "Dira Paes",
    "Isabel Teixeira",
    "Pedro Pascal",
    "Boyd Holbrook",
    "Paulina Gaitán",
    "Alberto Ammann",
    "Matt Damon",
    "Jodie Foster",
    "Sharlto Copley",
    "Diego Luna",
    "Will Smith",
    "Charlie Tahan",
    "Tommy Lee Jones",
    "Josh Brolin",
    "Jemaine Clement",
    "Javier Bardem",
    "Woody Harrelson",
    "Kelly Macdonald",
    "Giovanna Mezzogiorno",
    "Benjamin Bratt",
    "John Leguizamo",
    "Hugh Grant",
    "Colin Firth",
    "Emma Thompson",
    "Keira Knightley",
    "Rodrigo Santoro",
    "Liam Neeson",
    "Alan Rickman",
    "Bill Nighy",
    "Gerard Butler",
    "Lena Headey",
    "Michael Fassbender",
    "David Wenham",
    "Matthew Fox",
    "Evangeline Lilly",
    "Josh Holloway",
    "Terry O’Quinn",
    "Jorge Garcia",
    "Emilia Clarke",
    "Kit Harington",
    "Peter Dinklage",
    "Sophie Turner",
    "Sean Bean",
    "Gemma Chan",
    "Richard Madden",
    "Angelina Jolie",
    "Salma Hayek",
    "Kumail Nanjiani",
    "Brian Tyree Henry",
    "Barry Keoghan",
    "Alfred Molina",
    "Geoffrey Rush",
    "Antonio Banderas",
    "Ashley Judd",
    "Cillian Murphy",
    "Emily Blunt",
    "Robert Downey Jr.",
    "Florence Pugh",
    "Josh Hartnett",
    "Rami Malek",
    "Kenneth Branagh",
    "Leonardo DiCaprio",
    "Joseph Gordon-Levitt",
    "Elliot Page",
    "Tom Hardy",
    "Marion Cotillard",
    "Ken Watanabe",
    "Michael Caine",
    "Kate Winslet",
    "Billy Zane",
    "Kathy Bates",
    "Bill Paxton",
    "Helen McCrory",
    "Paul Anderson",
    "Sophie Rundle",
    "Anya Taylor-Joy",
    "Sam Neill",
    "Chris Evans",
    "Scarlett Johansson",
    "Mark Ruffalo",
    "Chris Hemsworth",
    "Brie Larson"
]

# ============================================================
# REQUISIÇÃO COM TENTATIVAS AUTOMÁTICAS
# ============================================================

def get(url):
    ultimo_erro = None

    for tentativa in range(3):
        try:
            requisicao = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "ConnectStars/1.0"
                }
            )

            with urllib.request.urlopen(
                requisicao,
                timeout=40
            ) as resposta:
                return resposta.read()

        except Exception as erro:
            ultimo_erro = erro

            if tentativa < 2:
                print(
                    f"    Conexão falhou. "
                    f"Tentativa {tentativa + 2}/3..."
                )
                time.sleep(3)

    raise ultimo_erro


# ============================================================
# BUSCAR ATOR NO TMDB
# ============================================================

def buscar_ator(nome):

    parametros = urllib.parse.urlencode({
        "api_key": KEY,
        "query": nome,
        "language": "pt-BR"
    })

    url = (
        "https://api.themoviedb.org/3/search/person?"
        + parametros
    )

    dados = json.loads(get(url))

    resultados = dados.get("results", [])

    resultados = [
        pessoa
        for pessoa in resultados
        if pessoa.get("profile_path")
        and pessoa.get("known_for_department") == "Acting"
    ]

    if not resultados:
        raise ValueError("Nenhum ator com foto encontrado")

    pessoa = max(
        resultados,
        key=lambda pessoa: pessoa.get("popularity", 0)
    )

    return pessoa


# ============================================================
# BAIXAR FOTO
# ============================================================

def baixar_foto(pessoa):

    caminho_foto = pessoa.get("profile_path")

    if not caminho_foto:
        raise ValueError("Ator sem foto disponível")

    url = (
        "https://image.tmdb.org/t/p/w185"
        + caminho_foto
    )

    return get(url)


# ============================================================
# EXECUÇÃO PRINCIPAL
# ============================================================

def main():

    os.makedirs(PASTA_FOTOS, exist_ok=True)

    fotos = {}
    faltando = []

    print("=" * 55)
    print("CONNECT STARS - DOWNLOAD DE FOTOS TMDB")
    print("=" * 55)
    print(f"Total de atores: {len(ATORES)}")
    print()

    for i, nome in enumerate(ATORES, 1):

        try:

            pessoa = buscar_ator(nome)

            imagem = baixar_foto(pessoa)

            nome_arquivo = (
                nome.replace(" ", "_")
                .replace("’", "")
                .replace("'", "")
                + ".jpg"
            )

            caminho = os.path.join(
                PASTA_FOTOS,
                nome_arquivo
            )

            with open(caminho, "wb") as arquivo:
                arquivo.write(imagem)

            imagem_base64 = base64.b64encode(
                imagem
            ).decode("utf-8")

            fotos[nome] = (
                "data:image/jpeg;base64,"
                + imagem_base64
            )

            print(
                f"[{i}/{len(ATORES)}] OK "
                f"{nome} -> TMDB: "
                f"{pessoa.get('name', 'Desconhecido')}"
            )

        except Exception as erro:

            faltando.append({
                "ator": nome,
                "erro": str(erro)
            })

            print(
                f"[{i}/{len(ATORES)}] FALTA "
                f"{nome} ({erro})"
            )

        # Pequena pausa para evitar excesso de requisições
        time.sleep(0.2)

    # ========================================================
    # SALVAR JSON
    # ========================================================

    with open(
        ARQUIVO_JSON,
        "w",
        encoding="utf-8"
    ) as arquivo:

        json.dump(
            fotos,
            arquivo,
            ensure_ascii=False,
            indent=2
        )

    # ========================================================
    # RELATÓRIO FINAL
    # ========================================================

    print()
    print("=" * 55)
    print("DOWNLOAD FINALIZADO")
    print("=" * 55)

    print(f"Fotos baixadas: {len(fotos)}")
    print(f"Atores sem foto: {len(faltando)}")

    print(f"\nArquivo JSON: {ARQUIVO_JSON}")
    print(f"Pasta de fotos: {PASTA_FOTOS}")

    if faltando:

        print("\nATORES QUE NÃO FORAM BAIXADOS:")

        for item in faltando:
            print(
                f"- {item['ator']}: {item['erro']}"
            )

        with open(
            os.path.join(BASE_DIR, "faltando.json"),
            "w",
            encoding="utf-8"
        ) as arquivo:

            json.dump(
                faltando,
                arquivo,
                ensure_ascii=False,
                indent=2
            )

        print("\nRelatório salvo em faltando.json")

    print("\nProcesso concluído!")


if __name__ == "__main__":
    main()
