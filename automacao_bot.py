import os
import sys
import time

import pandas as pd
import pyautogui

# ---------- configuracoes ----------
pyautogui.PAUSE = 0.15  # pausa entre cada acao (menor = mais rapido)

link = "https://dlp.hashtagtreinamentos.com/python/intensivao/login"

# dados de login lidos das variaveis de ambiente BOT_EMAIL e BOT_SENHA,
# para a senha nao ficar escrita no codigo (se nao existirem, usa os valores de exemplo)
EMAIL = os.environ.get("BOT_EMAIL", "seu-email@exemplo.com")
SENHA = os.environ.get("BOT_SENHA", "sua-senha")

# planilha de produtos: pode ser passada ao rodar (python automacao_bot.py outra.csv)
# se nenhuma for informada, usa produtos.csv
ARQUIVO_PRODUTOS = sys.argv[1] if len(sys.argv) > 1 else "produtos.csv"

# ---------- verificacoes antes de comecar ----------
# confere se a planilha existe antes de assumir o mouse e o teclado
if not os.path.exists(ARQUIVO_PRODUTOS):
    print(f"Arquivo {ARQUIVO_PRODUTOS} nao encontrado. Confira o nome e se voce esta na pasta certa.")
    raise SystemExit(1)

# le a planilha agora e confere as colunas, para nao descobrir um erro no meio do cadastro
COLUNAS_NECESSARIAS = ["codigo", "marca", "tipo", "categoria", "preco_unitario", "custo", "obs"]
tabela = pd.read_csv(ARQUIVO_PRODUTOS)
faltando = [coluna for coluna in COLUNAS_NECESSARIAS if coluna not in tabela.columns]
if faltando:
    print(f"A planilha {ARQUIVO_PRODUTOS} nao tem as colunas: {', '.join(faltando)}")
    raise SystemExit(1)

# ---------- automacao ----------

# passo 1: entrar no sistema da empresa
# abrir o navegador
pyautogui.press("win")
pyautogui.write("edge")
pyautogui.press("enter")

time.sleep(2)

pyautogui.hotkey("ctrl", "l") #seleciona a barra de endereco
pyautogui.write(link)
pyautogui.press("enter")
time.sleep(3)



# passo 2: fazer login
pyautogui.press("tab")
pyautogui.write(EMAIL)
pyautogui.press("tab") #passar para o botao
pyautogui.write(SENHA)
pyautogui.press("tab") #passar para o botao
pyautogui.press("enter")

time.sleep(3)

# Passo 3: a base de produtos ja foi lida e conferida no inicio

print(f"{len(tabela)} produtos para cadastrar")
inicio = time.time()  # marca o inicio para medir quanto tempo o cadastro levou

# Passo 4 e 5: cadastrar cada produto, repetindo ate o fim da tabela
for linha in tabela.index:
    # clicar no campo de código
    pyautogui.click(x=679, y=253)
    # pegar da tabela o valor do campo que a gente quer preencher
    codigo = tabela.loc[linha, "codigo"]
    # preencher o campo
    pyautogui.write(str(codigo))
    # passar para o proximo campo
    pyautogui.press("tab")
    # preencher o campo
    pyautogui.write(str(tabela.loc[linha, "marca"]))
    pyautogui.press("tab")
    pyautogui.write(str(tabela.loc[linha, "tipo"]))
    pyautogui.press("tab")
    pyautogui.write(str(tabela.loc[linha, "categoria"]))
    pyautogui.press("tab")
    pyautogui.write(str(tabela.loc[linha, "preco_unitario"]))
    pyautogui.press("tab")
    pyautogui.write(str(tabela.loc[linha, "custo"]))
    pyautogui.press("tab")
    obs = tabela.loc[linha, "obs"]
    if not pd.isna(obs):
        pyautogui.write(str(tabela.loc[linha, "obs"]))
    pyautogui.press("tab")
    pyautogui.press("enter") # cadastra o produto (botao enviar)
    # espera o site processar o cadastro antes de comecar o proximo produto
    time.sleep(0.5)
    # dar scroll de tudo pra cima
    pyautogui.scroll(5000)
    print(f"Produto {linha + 1} de {len(tabela)} cadastrado")

duracao = time.time() - inicio
print(f"Cadastro concluido! {len(tabela)} produtos em {duracao / 60:.1f} minutos")
