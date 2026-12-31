"""Conferencias da planilha de produtos, feitas antes de o bot assumir o mouse e o teclado.

Ficam separadas do automacao_bot.py para poderem ser testadas sem abrir o site nem mexer no mouse.
"""

import pandas as pd

# colunas que a planilha precisa ter, na mesma ordem dos campos do formulario de cadastro
COLUNAS_NECESSARIAS = ["codigo", "marca", "tipo", "categoria", "preco_unitario", "custo", "obs"]


def colunas_faltando(tabela):
    """Colunas necessarias que a planilha nao tem (lista vazia se estiver tudo certo)."""
    return [coluna for coluna in COLUNAS_NECESSARIAS if coluna not in tabela.columns]


def conferir_valores(tabela, primeiro=1):
    """Procura campos vazios e valores com acento, do produto "primeiro" ate o fim da planilha.

    Um campo vazio seria pulado e o produto ficaria incompleto no site: so a obs pode ficar em branco.
    E o pyautogui pula, sem avisar, as letras com acento ("Câmera" seria digitado "Cmera").
    Devolve duas listas de avisos: a dos campos vazios e a dos valores com acento.
    """
    vazios = []
    com_acento = []
    for numero, linha in enumerate(tabela.index[primeiro - 1:], start=primeiro):
        for coluna in COLUNAS_NECESSARIAS:
            valor = tabela.loc[linha, coluna]
            if pd.isna(valor) or not valor.strip():
                if coluna != "obs":
                    vazios.append(f"  produto {numero}, coluna {coluna}")
            elif not valor.isascii():
                com_acento.append(f"  produto {numero}, coluna {coluna}: {valor}")
    return vazios, com_acento
