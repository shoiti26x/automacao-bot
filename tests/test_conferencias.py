"""Testes das conferencias da planilha. Para rodar: python -m unittest"""

import unittest

import pandas as pd

from conferencias import COLUNAS_NECESSARIAS, colunas_faltando, conferir_valores


def produto(**mudancas):
    """Cria um produto certo; cada teste muda so o campo que quer conferir."""
    valores = {
        "codigo": "MOLO000251",
        "marca": "Logitech",
        "tipo": "Mouse",
        "categoria": "1",
        "preco_unitario": "25.95",
        "custo": "6.50",
        "obs": None,
    }
    valores.update(mudancas)
    return valores


class TestColunasFaltando(unittest.TestCase):
    def test_planilha_completa(self):
        self.assertEqual(colunas_faltando(pd.DataFrame([produto()])), [])

    def test_mostra_as_colunas_que_faltam(self):
        tabela = pd.DataFrame([produto()]).drop(columns=["marca", "custo"])
        self.assertEqual(colunas_faltando(tabela), ["marca", "custo"])


class TestConferirValores(unittest.TestCase):
    def test_obs_vazia_nao_e_problema(self):
        self.assertEqual(conferir_valores(pd.DataFrame([produto()])), ([], []))

    def test_campo_vazio_ou_so_com_espacos(self):
        tabela = pd.DataFrame([produto(marca=None), produto(custo="  ")])
        vazios, com_acento = conferir_valores(tabela)
        self.assertEqual(vazios, ["  produto 1, coluna marca", "  produto 2, coluna custo"])
        self.assertEqual(com_acento, [])

    def test_valor_com_acento(self):
        # a obs pode ficar vazia, mas se tiver acento tambem precisa de aviso
        tabela = pd.DataFrame([produto(tipo="Câmera", obs="promoção")])
        vazios, com_acento = conferir_valores(tabela)
        self.assertEqual(vazios, [])
        self.assertEqual(com_acento, ["  produto 1, coluna tipo: Câmera", "  produto 1, coluna obs: promoção"])

    def test_ignora_os_produtos_antes_do_primeiro(self):
        # ao continuar do produto 2, o problema do produto 1 (ja cadastrado) nao importa mais
        tabela = pd.DataFrame([produto(marca=None), produto(), produto(marca=None)])
        vazios, _ = conferir_valores(tabela, primeiro=2)
        self.assertEqual(vazios, ["  produto 3, coluna marca"])


class TestPlanilhaDeExemplo(unittest.TestCase):
    def test_produtos_csv_passa_nas_conferencias(self):
        tabela = pd.read_csv("produtos.csv", dtype=str)
        self.assertEqual(list(tabela.columns), COLUNAS_NECESSARIAS)
        self.assertEqual(conferir_valores(tabela), ([], []))


if __name__ == "__main__":
    unittest.main()
