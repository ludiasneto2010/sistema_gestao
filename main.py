
from database import criar_tabela

from produtos import (
    cadastrar_produto,
    listar_produtos,
    listar_produtos_inativos,
    buscar_produto,
    atualizar_produto,
)

from controle_estoque import (
    registrar_colheita,
    registrar_venda,
    registrar_perda,
    listar_movimentacoes,
    buscar_movimentacoes,
    listar_estoque_baixo,
)

from relatorio import (
    relatorio_vendas,
    faturamento_por_produto,
    relatorio_perdas,
    historico_perdas,
    relatorio_colheitas,
    resumo_producao,
)


def mostrar_menu():
    print("\n" + "=" * 55)
    print("          SISTEMA DE GESTÃO DO PRODUTOR")
    print("=" * 55)

    print("\n[1] GESTÃO DE PRODUTOS")
    print("  1 - Cadastrar produto")
    print("  2 - Listar produtos ativos")
    print("  3 - Listar produtos inativos")
    print("  4 - Buscar produto")
    print("  5 - Atualizar produto")

    print("\n[2] CONTROLE DE ESTOQUE")
    print("  6 - Registrar colheita")
    print("  7 - Registrar venda")
    print("  8 - Registrar perda")
    print("  9 - Listar movimentações")
    print(" 10 - Buscar movimentações")
    print(" 11 - Produtos com estoque baixo")

    print("\n[3] RELATÓRIOS")
    print(" 12 - Relatório de vendas")
    print(" 13 - Faturamento por produto")
    print(" 14 - Relatório de perdas")
    print(" 15 - Histórico de perdas")
    print(" 16 - Relatório de colheitas")
    print(" 17 - Resumo geral da produção")

    print("\n" + "-" * 55)
    print("  0 - Sair")
    print("-" * 55)


def executar_sistema():
    criar_tabela()

    while True:
        mostrar_menu()

        opcao = input("\nEscolha uma opção: ").strip()

        if opcao == "1":
            cadastrar_produto()
        elif opcao == "2":
            listar_produtos()
        elif opcao == "3":
            listar_produtos_inativos()
        elif opcao == "4":
            buscar_produto()
        elif opcao == "5":
            atualizar_produto()
        elif opcao == "6":
            registrar_colheita()
        elif opcao == "7":
            registrar_venda()
        elif opcao == "8":
            registrar_perda()
        elif opcao == "9":
            listar_movimentacoes()
        elif opcao == "10":
            buscar_movimentacoes()
        elif opcao == "11":
            listar_estoque_baixo()
        elif opcao == "12":
            relatorio_vendas()
        elif opcao == "13":
            faturamento_por_produto()
        elif opcao == "14":
            relatorio_perdas()
        elif opcao == "15":
            historico_perdas()
        elif opcao == "16":
            relatorio_colheitas()
        elif opcao == "17":
            resumo_producao()
        elif opcao == "0":
            print("\n" + "=" * 55)
            print("       SISTEMA ENCERRADO COM SUCESSO")
            print("=" * 55)
            break
        else:
            print("\n[ERRO] Opção inválida. Tente novamente.")

        input("\nPressione ENTER para voltar ao menu...")


if __name__ == "__main__":
    executar_sistema()
