import os
import sys
import time
import webbrowser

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
# (a ordem e a mesma dos campos do formulario de cadastro)
COLUNAS_NECESSARIAS = ["codigo", "marca", "tipo", "categoria", "preco_unitario", "custo", "obs"]
# dtype=str le tudo como texto, para digitar igual a planilha: sem isso, 25.00 vira 25.0 e 007 vira 7
tabela = pd.read_csv(ARQUIVO_PRODUTOS, dtype=str)
faltando = [coluna for coluna in COLUNAS_NECESSARIAS if coluna not in tabela.columns]
if faltando:
    print(f"A planilha {ARQUIVO_PRODUTOS} nao tem as colunas: {', '.join(faltando)}")
    raise SystemExit(1)

# produto em que o cadastro comeca, para continuar de onde parou se o bot for interrompido
# (python automacao_bot.py produtos.csv 120 comeca no produto 120; sem o numero, comeca no 1)
try:
    primeiro = int(sys.argv[2]) if len(sys.argv) > 2 else 1
except ValueError:
    primeiro = 0  # nao e um numero: cai no aviso abaixo
if not 1 <= primeiro <= len(tabela):
    print(f"Produto inicial invalido. Use um numero de 1 a {len(tabela)}.")
    raise SystemExit(1)


def mostrar_problemas(problemas):
    """Mostra so os 10 primeiros problemas da planilha, para nao encher o terminal."""
    print("\n".join(problemas[:10]))
    if len(problemas) > 10:
        print(f"  ... e mais {len(problemas) - 10}")


# um campo vazio seria pulado e o produto ficaria incompleto no site: so a obs pode ficar em branco
# e o pyautogui pula, sem avisar, as letras com acento ("Câmera" seria digitado "Cmera"),
# entao confere os produtos que vao ser cadastrados e para antes de gravar algo errado no site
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
if vazios:
    print("So a coluna obs pode ficar vazia. Preencha estes campos na planilha:")
    mostrar_problemas(vazios)
if com_acento:
    print("O bot nao consegue digitar acentos nem simbolos especiais. Troque estes valores na planilha:")
    mostrar_problemas(com_acento)
if vazios or com_acento:
    raise SystemExit(1)

# ---------- automacao ----------

proximo = primeiro  # produto que ainda falta cadastrar, para saber de onde continuar se o bot parar

# o try comeca ja na contagem regressiva, para a interrupcao tambem ser tratada antes do login
try:
    # aviso antes de assumir o mouse e o teclado, para dar tempo de largar o computador
    # para parar o bot no meio, leve o mouse para o canto superior esquerdo da tela ou aperte Ctrl+C no terminal
    for segundos in range(5, 0, -1):
        print(f"O bot comeca em {segundos}... (nao mexa no mouse e no teclado)")
        time.sleep(1)

    # passo 1: entrar no sistema da empresa
    # abre o site no navegador padrao do sistema (funciona no Windows, Linux e macOS)
    webbrowser.open(link)
    time.sleep(5)  # espera o navegador abrir e o site carregar

    # passo 2: fazer login
    pyautogui.press("tab")
    pyautogui.write(EMAIL)
    pyautogui.press("tab") #passar para o botao
    pyautogui.write(SENHA)
    pyautogui.press("tab") #passar para o botao
    pyautogui.press("enter")

    time.sleep(3)

    # Passo 3: a base de produtos ja foi lida e conferida no inicio

    total = len(tabela) - primeiro + 1  # quantos produtos serao cadastrados nesta vez
    print(f"{total} produtos para cadastrar, comecando no produto {primeiro}")
    inicio = time.time()  # marca o inicio para medir quanto tempo o cadastro levou

    # Passo 4 e 5: cadastrar cada produto, repetindo ate o fim da tabela
    for posicao, linha in enumerate(tabela.index[primeiro - 1:], start=primeiro):
        # clicar no primeiro campo do formulario (codigo)
        pyautogui.click(x=679, y=253)
        # preencher os campos na mesma ordem do formulario, usando tab para passar ao proximo
        for coluna in COLUNAS_NECESSARIAS:
            valor = tabela.loc[linha, coluna]
            if not pd.isna(valor):  # obs vazia na planilha fica em branco
                pyautogui.write(valor)
            pyautogui.press("tab")
        pyautogui.press("enter") # cadastra o produto (botao enviar)
        proximo = posicao + 1
        # espera o site processar o cadastro antes de comecar o proximo produto
        time.sleep(0.5)
        # dar scroll de tudo pra cima
        pyautogui.scroll(5000)
        # estimativa do tempo restante, com base na media de tempo por produto ate agora
        media_por_produto = (time.time() - inicio) / (posicao - primeiro + 1)
        faltam_minutos = media_por_produto * (len(tabela) - posicao) / 60
        print(f"Produto {posicao} de {len(tabela)} cadastrado (faltam ~{faltam_minutos:.1f} min)")
except (pyautogui.FailSafeException, KeyboardInterrupt):
    # mouse no canto da tela (FailSafeException) ou Ctrl+C no terminal (KeyboardInterrupt):
    # para e mostra como continuar, em vez do erro do Python
    print("\nBot interrompido.")
    if proximo > len(tabela):
        print("Todos os produtos ja tinham sido cadastrados.")
    else:
        print(f"Para continuar, rode: python automacao_bot.py \"{ARQUIVO_PRODUTOS}\" {proximo}")
    raise SystemExit(1)

duracao = time.time() - inicio
print(f"Cadastro concluido! {total} produtos em {duracao / 60:.1f} minutos")
