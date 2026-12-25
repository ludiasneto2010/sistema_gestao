
from database import conectar


def titulo(texto):
    print("\n" + "=" * 70)
    print(f" {texto.upper()}")
    print("=" * 70)


def relatorio_vendas():
    conexao = conectar()

    titulo("Relatório de vendas")

    resultado = conexao.execute("""
        SELECT COUNT(*), COALESCE(SUM(valor_total), 0)
        FROM movimentacoes
        WHERE tipo = 'venda'
    """).fetchone()

    conexao.close()

    quantidade_vendas = resultado[0]
    faturamento = resultado[1]

    print(f"\n{'Quantidade de vendas:':<30} {quantidade_vendas}")
    print(f"{'Faturamento total:':<30} R$ {faturamento:.2f}")
    print("\n" + "-" * 70)


def faturamento_por_produto():
    conexao = conectar()

    titulo("Faturamento por produto")

    resultados = conexao.execute("""
        SELECT
            p.nome,
            p.unidade_medida,
            SUM(m.quantidade),
            SUM(m.valor_total)
        FROM movimentacoes m
        JOIN produtos p ON p.id = m.produto_id
        WHERE m.tipo = 'venda'
        GROUP BY p.id, p.nome, p.unidade_medida
        ORDER BY SUM(m.valor_total) DESC
    """).fetchall()

    conexao.close()

    if not resultados:
        print("\nNenhuma venda registrada.")
        return

    print(
        f"\n{'PRODUTO':<22}"
        f"{'QUANTIDADE':>15}"
        f"{'FATURAMENTO':>20}"
    )
    print("-" * 60)

    faturamento_total = 0

    for resultado in resultados:
        nome = resultado[0]
        unidade = resultado[1]
        quantidade = resultado[2]
        faturamento = resultado[3]

        faturamento_total += faturamento

        print(
            f"{nome:<22}"
            f"{quantidade:>9g} {unidade:<5}"
            f"R$ {faturamento:>12.2f}"
        )

    print("-" * 60)
    print(f"{'FATURAMENTO TOTAL:':<37} R$ {faturamento_total:.2f}")


def relatorio_perdas():
    conexao = conectar()

    titulo("Relatório de perdas")

    resultados = conexao.execute("""
        SELECT
            p.nome,
            p.unidade_medida,
            SUM(m.quantidade)
        FROM movimentacoes m
        JOIN produtos p ON p.id = m.produto_id
        WHERE m.tipo = 'perda'
        GROUP BY p.id, p.nome, p.unidade_medida
        ORDER BY SUM(m.quantidade) DESC
    """).fetchall()

    conexao.close()

    if not resultados:
        print("\nNenhuma perda registrada.")
        return

    print(f"\n{'PRODUTO':<30} {'QUANTIDADE PERDIDA':>25}")
    print("-" * 60)

    total_perdas = 0

    for resultado in resultados:
        nome = resultado[0]
        unidade = resultado[1]
        quantidade = resultado[2]

        total_perdas += quantidade

        print(f"{nome:<30} {quantidade:>12g} {unidade}")

    print("-" * 60)
    print(f"{'TOTAL DE PERDAS:':<30} {total_perdas:g}")


def historico_perdas():
    conexao = conectar()

    titulo("Histórico de perdas")

    resultados = conexao.execute("""
        SELECT
            p.nome,
            p.unidade_medida,
            m.quantidade,
            m.observacao,
            m.data
        FROM movimentacoes m
        JOIN produtos p ON p.id = m.produto_id
        WHERE m.tipo = 'perda'
        ORDER BY m.data DESC, m.id DESC
    """).fetchall()

    conexao.close()

    if not resultados:
        print("\nNenhuma perda registrada.")
        return

    for resultado in resultados:
        print("\n" + "-" * 70)
        print(f" Produto:    {resultado[0]}")
        print(f" Quantidade: {resultado[2]:g} {resultado[1]}")
        print(f" Motivo:     {resultado[3]}")
        print(f" Data:       {resultado[4]}")

    print("\n" + "-" * 70)


def relatorio_colheitas():
    conexao = conectar()

    titulo("Relatório de colheitas")

    resultados = conexao.execute("""
        SELECT
            p.nome,
            p.unidade_medida,
            SUM(m.quantidade)
        FROM movimentacoes m
        JOIN produtos p ON p.id = m.produto_id
        WHERE m.tipo = 'colheita'
        GROUP BY p.id, p.nome, p.unidade_medida
        ORDER BY SUM(m.quantidade) DESC
    """).fetchall()

    conexao.close()

    if not resultados:
        print("\nNenhuma colheita registrada.")
        return

    print(f"\n{'PRODUTO':<30} {'QUANTIDADE COLHIDA':>25}")
    print("-" * 60)

    total_colhido = 0

    for resultado in resultados:
        nome = resultado[0]
        unidade = resultado[1]
        quantidade = resultado[2]

        total_colhido += quantidade

        print(f"{nome:<30} {quantidade:>12g} {unidade}")

    print("-" * 60)
    print(f"{'TOTAL COLHIDO:':<30} {total_colhido:g}")


def resumo_producao():
    conexao = conectar()

    titulo("Resumo geral da produção")

    resultados = conexao.execute("""
        SELECT
            p.nome,
            p.unidade_medida,
            COALESCE(SUM(
                CASE WHEN m.tipo = 'colheita'
                THEN m.quantidade ELSE 0 END
            ), 0),
            COALESCE(SUM(
                CASE WHEN m.tipo = 'venda'
                THEN m.quantidade ELSE 0 END
            ), 0),
            COALESCE(SUM(
                CASE WHEN m.tipo = 'perda'
                THEN m.quantidade ELSE 0 END
            ), 0),
            p.quantidade
        FROM produtos p
        LEFT JOIN movimentacoes m ON p.id = m.produto_id
        GROUP BY p.id, p.nome, p.unidade_medida, p.quantidade
        ORDER BY p.nome
    """).fetchall()

    conexao.close()

    if not resultados:
        print("\nNenhum produto cadastrado.")
        return

    print(
        f"\n{'PRODUTO':<18}"
        f"{'COLHIDO':>12}"
        f"{'VENDIDO':>12}"
        f"{'PERDIDO':>12}"
        f"{'ESTOQUE':>12}"
    )
    print("-" * 70)

    for resultado in resultados:
        nome = resultado[0]
        unidade = resultado[1]
        colhido = resultado[2]
        vendido = resultado[3]
        perdido = resultado[4]
        estoque = resultado[5]

        print(
            f"{nome:<18}"
            f"{colhido:>8g} {unidade:<3}"
            f"{vendido:>8g} {unidade:<3}"
            f"{perdido:>8g} {unidade:<3}"
            f"{estoque:>8g} {unidade:<3}"
        )

    print("-" * 70)
