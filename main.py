import tkinter as tk
from tkinter import messagebox, simpledialog
from random import choice
import os

def arquivo_existe(nome):
    return os.path.exists(nome)

def criar_arquivo(nome):
    try:
        a = open(nome, 'wt+')
        a.close()
    except:
        print('Erro ao criar arquivo.')

def cadastrar(arq, nome, vitorias, dinheiro):
    try:
        with open(arq, 'at', encoding='utf-8') as a:
            a.write(f'Nome:{nome}; Vitorias:{vitorias}; Dinheiro:{dinheiro};\n')
    except:
        print('Houve um ERRO ao cadastrar os dados.')

def ler_arquivo(arq):
    conteudo = ""
    try:
        with open(arq, 'rt', encoding='utf-8') as a:
            for linha in a:
                dado = linha.split(';')  # Separa a linha por ponto e vírgula.
                if len(dado) >= 3:
                    conteudo += f"{dado[0]} | {dado[1]} | {dado[2]}\n"
    except: return "Erro ao carregar ranking."
    return conteudo

def sorteia():
    global lista_de_cartas
    if len(lista_de_cartas) == 0: return 0
    sort = choice(lista_de_cartas)
    lista_de_cartas.remove(sort)
    return sort

class BlackjackGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Casino Blackjack")
        self.root.geometry("600x550")
        self.root.configure(bg="#2d5a27")  # Verde Cassino

        # Variáveis de Estado
        self.din = 100
        self.vit = self.der = self.dwr = self.apt = 0
        self.jog = self.dea = 0
        self.nam = simpledialog.askstring("Nome", "Seu nome:", initialvalue="Jogador 1") or "Anônimo"

        self.setup_ui()
        self.update_ui()

    def setup_ui(self):
        # Estilo de Fontes
        title_font = ("Helvetica", 24, "bold")
        label_font = ("Helvetica", 12)
        score_font = ("Helvetica", 16, "bold")

        # Header
        tk.Label(self.root, text="♣ BLACKJACK ♣", font=title_font, bg="#2d5a27", fg="#ffd700").pack(pady=10)
        
        # Painel de Status
        self.frame_status = tk.Frame(self.root, bg="#1e3e1a", padx=10, pady=5)
        self.frame_status.pack(fill="x", padx=20)
        
        self.lbl_info = tk.Label(self.frame_status, text="", font=label_font, bg="#1e3e1a", fg="white")
        self.lbl_info.pack(side="left")
        
        self.lbl_wallet = tk.Label(self.frame_status, text="", font=label_font, bg="#1e3e1a", fg="#00ff00")
        self.lbl_wallet.pack(side="right")

        # Área do Jogo (Mesa)
        self.mesa = tk.Frame(self.root, bg="#2d5a27", pady=20)
        self.mesa.pack(expand=True, fill="both")

        # Dealer Area
        self.area_dealer = tk.LabelFrame(self.mesa, text="Dealer", bg="#2d5a27", fg="white", font=label_font)
        self.area_dealer.pack(pady=10, padx=50, fill="x")
        self.lbl_score_dealer = tk.Label(self.area_dealer, text="Score: 0", bg="#2d5a27", fg="white")
        self.lbl_score_dealer.pack()

        # Player Area
        self.area_jogador = tk.LabelFrame(self.mesa, text=self.nam, bg="#2d5a27", fg="white", font=label_font)
        self.area_jogador.pack(pady=10, padx=50, fill="x")
        self.lbl_score_jogador = tk.Label(self.area_jogador, text="Score: 0", bg="#2d5a27", fg="white")
        self.lbl_score_jogador.pack()

        # Controles
        self.controles = tk.Frame(self.root, bg="#1e3e1a", pady=15)
        self.controles.pack(fill="x")

        self.btn_aposta = tk.Button(self.controles, text="APOSTAR", command=self.acao_apostar, bg="#ffd700", fg="black", font=("Arial", 10, "bold"), width=12)
        self.btn_aposta.pack(side="left", padx=20)

        self.btn_pedir = tk.Button(self.controles, text="HIT (Pedir)", command=self.acao_pedir, bg="#ffffff", state="disabled", width=10)
        self.btn_pedir.pack(side="left", padx=5)

        self.btn_parar = tk.Button(self.controles, text="STAND (Parar)", command=self.acao_parar, bg="#ffffff", state="disabled", width=12)
        self.btn_parar.pack(side="left", padx=5)

        self.lbl_cartas_restantes = tk.Label(self.root, text="", bg="#2d5a27", fg="#ffffff", font=("Arial", 8))
        self.lbl_cartas_restantes.pack(side="bottom")

    def update_ui(self):
        self.lbl_info.config(text=f"Vitórias: {self.vit} | Derrotas: {self.der} | Empates: {self.dwr}")
        self.lbl_wallet.config(text=f"Saldo: R$ {self.din}")
        self.lbl_score_jogador.config(text=f"Sua Pontuação: {self.jog}")
        self.lbl_score_dealer.config(text=f"Dealer: {self.dea if self.dea > 0 else '?'}")
        self.lbl_cartas_restantes.config(text=f"Baralho: {len(lista_de_cartas)} cartas")
        
        # Controle de estado dos botões
        em_jogo = self.apt > 0
        self.btn_pedir.config(state="normal" if em_jogo else "disabled")
        self.btn_parar.config(state="normal" if em_jogo else "disabled")
        self.btn_aposta.config(state="disabled" if em_jogo else "normal")

    def calcular_valor_carta(self, carta, pontuacao_atual):
        if carta > 10: # J, Q, K
            return 10
        if carta == 1: # Ás
            return 11 if pontuacao_atual + 11 <= 21 else 1
        return carta

    def acao_apostar(self):
        valor = simpledialog.askinteger("Aposta", f"Quanto deseja apostar?\n(Saldo: R${self.din})", minvalue=1, maxvalue=self.din)
        if valor:
            self.apt = valor
            self.din -= valor
            carta = sorteia()
            self.jog = self.calcular_valor_carta(carta, 0)
            self.dea = 0
            self.update_ui()

    def acao_pedir(self):
        carta = sorteia()
        self.jog += self.calcular_valor_carta(carta, self.jog)
        self.update_ui()
        if self.jog > 21:
            self.finalizar_rodada()

    def acao_parar(self):
        while self.dea < 17:
            carta = sorteia()
            self.dea += self.calcular_valor_carta(carta, self.dea)
        self.finalizar_rodada()

    def finalizar_rodada(self):
        res_msg = ""
        if self.jog > 21:
            self.der += 1
            res_msg = "Você ESTOUROU! Dealer vence."
        elif self.dea > 21:
            self.vit += 1
            self.din += self.apt * 2
            res_msg = "Dealer ESTOUROU! Você venceu!"
        elif self.jog > self.dea:
            self.vit += 1
            self.din += self.apt * 2
            res_msg = f"Você venceu com {self.jog}!"
        elif self.dea > self.jog:
            self.der += 1
            res_msg = f"Dealer venceu com {self.dea}."
        else:
            self.dwr += 1
            self.din += self.apt
            res_msg = "Empate!"

        self.update_ui()
        messagebox.showinfo("Fim da Rodada", res_msg)
        self.apt = 0
        self.jog = self.dea = 0
        self.verificar_fim_de_jogo()
        self.update_ui()

    def verificar_fim_de_jogo(self):
        global lista_de_cartas
        if self.din <= 0:
            messagebox.showerror("FALÊNCIA", "Seu dinheiro acabou!")
            cadastrar(arq, self.nam, self.vit, self.din)
            ranking = ler_arquivo(arq)
            messagebox.showinfo("Ranking", ranking)
            self.root.destroy()
        elif len(lista_de_cartas) < 10:
            messagebox.showinfo("Fim do Baralho", "As cartas acabaram. Embaralhando novo deck...")
            lista_de_cartas = [i for i in range(1, 14)] * 4

#programa principal
lista_de_cartas = [i for i in range(1, 14)] * 4
arq = 'ranking.txt'
if not arquivo_existe(arq):
    criar_arquivo(arq)

root = tk.Tk()
game = BlackjackGame(root)
root.mainloop()
