#Daniel Rodrigues Martins 19.1.8147
#TP02 de Aeds2
import struct
import os

STATUS_ATIVO = 0
STATUS_REMOVIDO = 1


class Bloco:
    def __init__(self, tamanho):
        self.tamanho = tamanho
        self.dados = bytearray(tamanho)
        self.usado = 0

    def espaco_livre(self):
        return self.tamanho - self.usado


class GerenciadorArquivo:

    def __init__(self, nome_arquivo, tamanho_bloco=512):
        self.nome_arquivo = nome_arquivo
        self.tamanho_bloco = tamanho_bloco
        self.blocos = []

        if os.path.exists(nome_arquivo):
            self._carregar()
        else:
            self._salvar()

    def _carregar(self):
        self.blocos = []
        with open(self.nome_arquivo, "rb") as f:
            while True:
                dados = f.read(self.tamanho_bloco)
                if not dados:
                    break
                bloco = Bloco(self.tamanho_bloco)
                bloco.dados[:] = dados
                bloco.usado = self._calcular_usado(bloco)
                self.blocos.append(bloco)

    def _salvar(self):
        with open(self.nome_arquivo, "wb") as f:
            for bloco in self.blocos:
                f.write(bloco.dados)

    def _calcular_usado(self, bloco):
        pos = 0
        total = 0

        while pos + 5 <= bloco.tamanho:
            status = bloco.dados[pos]
            if status not in (STATUS_ATIVO, STATUS_REMOVIDO):
                break

            tamanho = struct.unpack("I", bloco.dados[pos+1:pos+5])[0]
            total = pos + 5 + tamanho
            pos += 5 + tamanho

        return total



    def inserir(self, texto):
        dados = texto.encode()
        tamanho = len(dados)
        registro = struct.pack("B", STATUS_ATIVO) + struct.pack("I", tamanho) + dados

        for bloco in self.blocos:
            if bloco.espaco_livre() >= len(registro):
                bloco.dados[bloco.usado:bloco.usado+len(registro)] = registro
                bloco.usado += len(registro)
                self._salvar()
                print("Inserido em bloco existente.")
                return

        novo = Bloco(self.tamanho_bloco)
        novo.dados[0:len(registro)] = registro
        novo.usado = len(registro)
        self.blocos.append(novo)
        self._salvar()
        print("Inserido em novo bloco.")

    def listar(self):
        for i, bloco in enumerate(self.blocos):
            pos = 0
            print(f"\nBloco {i+1}")
            while pos + 5 <= bloco.usado:
                status = bloco.dados[pos]
                tamanho = struct.unpack("I", bloco.dados[pos+1:pos+5])[0]
                dados = bloco.dados[pos+5:pos+5+tamanho].decode()

                if status == STATUS_ATIVO:
                    print("[ATIVO]", dados)
                else:
                    print("[REMOVIDO]", dados)

                pos += 5 + tamanho


    def excluir(self, texto_busca):
        for bloco in self.blocos:
            pos = 0
            while pos + 5 <= bloco.usado:
                status = bloco.dados[pos]
                tamanho = struct.unpack("I", bloco.dados[pos+1:pos+5])[0]
                dados = bloco.dados[pos+5:pos+5+tamanho].decode()

                if status == STATUS_ATIVO and texto_busca in dados:
                    bloco.dados[pos] = STATUS_REMOVIDO
                    self._salvar()
                    print("Registro removido.")
                    return

                pos += 5 + tamanho

        print("Não encontrado.")


    def editar(self, texto_busca, novo_texto):
        for bloco in self.blocos:
            pos = 0
            while pos + 5 <= bloco.usado:
                status = bloco.dados[pos]
                tamanho = struct.unpack("I", bloco.dados[pos+1:pos+5])[0]
                dados = bloco.dados[pos+5:pos+5+tamanho].decode()

                if status == STATUS_ATIVO and texto_busca in dados:
                    novo_bytes = novo_texto.encode()
                    novo_tam = len(novo_bytes)

                    if novo_tam <= tamanho:
                        bloco.dados[pos+5:pos+5+novo_tam] = novo_bytes
                        print("Atualizado no mesmo espaço.")
                    else:
                        bloco.dados[pos] = STATUS_REMOVIDO
                        self.inserir(novo_texto)
                        print("Realocado.")
                    self._salvar()
                    return

                pos += 5 + tamanho

        print("Não encontrado.")


    def reorganizar(self):

        ativos = []

        # coleta registros ativos
        for bloco in self.blocos:
            pos = 0
            while pos + 5 <= bloco.usado:
                status = bloco.dados[pos]
                tamanho = struct.unpack("I", bloco.dados[pos+1:pos+5])[0]
                dados = bloco.dados[pos+5:pos+5+tamanho]

                if status == STATUS_ATIVO:
                    ativos.append(dados.decode())

                pos += 5 + tamanho

        # limpa estrutura atual
        self.blocos = []

        # reinsere apenas ativos
        for texto in ativos:
            self.inserir(texto)

        print("Reorganização concluída.")


    def relatorio(self):
        total_blocos = len(self.blocos)
        capacidade_total = total_blocos * self.tamanho_bloco
        bytes_utilizados = 0
        ativos = 0
        removidos = 0

        for bloco in self.blocos:
            pos = 0
            while pos + 5 <= bloco.usado:
                status = bloco.dados[pos]
                tamanho = struct.unpack("I", bloco.dados[pos+1:pos+5])[0]

                if status == STATUS_ATIVO:
                    bytes_utilizados += tamanho
                    ativos += 1
                else:
                    removidos += 1

                pos += 5 + tamanho

        eficiencia = (bytes_utilizados / capacidade_total) * 100 if capacidade_total else 0

        print("\n===== RELATÓRIO =====")
        print("Blocos:", total_blocos)
        print("Capacidade total:", capacidade_total)
        print("Registros ativos:", ativos)
        print("Registros removidos:", removidos)
        print("Eficiência:", f"{eficiencia:.2f}%")

def main():

    nome_arquivo = "alunos.dat"
    tamanho_bloco = 512

    ger = GerenciadorArquivo(nome_arquivo, tamanho_bloco)

    while True:
        print("\n======= TP02 - MENU =======")
        print("1 - Inserir registro")
        print("2 - Listar registros")
        print("3 - Excluir registro")
        print("4 - Editar registro")
        print("5 - Reorganizar arquivo")
        print("6 - Relatório")
        print("0 - Sair")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            texto = input("Digite o registro (texto livre): ")
            ger.inserir(texto)

        elif opcao == "2":
            ger.listar()

        elif opcao == "3":
            texto = input("Digite parte do texto para remover: ")
            ger.excluir(texto)

        elif opcao == "4":
            busca = input("Digite parte do texto para buscar: ")
            novo = input("Digite o novo texto: ")
            ger.editar(busca, novo)

        elif opcao == "5":
            print("\n===== ANTES =====")
            ger.relatorio()

            ger.reorganizar()

            print("\n===== APÓS REORGANIZAÇÃO =====")
            ger.relatorio()

        elif opcao == "6":
            ger.relatorio()

        elif opcao == "0":
            print("Encerrando...")
            break

        else:
            print("Opção inválida.")


if __name__ == "__main__":
    main()