

import sqlite3
import math
from database import conectar


def titulo(texto):
    print("\n" + "=" * 65)
    print(f" {texto.upper()}")
    print("=" * 65)


def registrar_colheita():
    conexao = conectar()

    titulo("Registrar colheita")

    try:
        id_produto = int(input("ID do produto: "))
    except ValueError:
        print("\n[ERRO] Digite um ID numérico válido.")
        conexao.close()
        return

    produto = conexao.execute(
        "SELECT nome, unidade_medida, ativo FROM produtos WHERE id = ?",
        (id_produto,)
    ).fetchone()

    if produto is None:
        print("\n[AVISO] Produto não encontrado.")
        conexao.close()
        return

    if produto[2] == 0:
        print("\n[AVISO] Não é possível registrar colheita de um produto inativo.")
        conexao.close()
        return

    try:
        quantidade = float(input("Quantidade colhida: "))

        if not math.isfinite(quantidade) or quantidade <= 0:
            print("\n[ERRO] A quantidade deve ser um número positivo.")
            conexao.close()
            return

    except ValueError:
        print("\n[ERRO] Digite uma quantidade válida.")
        conexao.close()
        return

    try:
        conexao.execute(
            "UPDATE produtos SET quantidade = quantidade + ? WHERE id = ?",
            (quantidade, id_produto)
        )

        conexao.execute("""
            INSERT INTO movimentacoes (produto_id, tipo, quantidade)
            VALUES (?, 'colheita', ?)
        """, (id_produto, quantidade))

        conexao.commit()

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"\n[ERRO] Não foi possível registrar a colheita: {erro}")
        return

    finally:
        conexao.close()

    print("\n[SUCESSO] Colheita registrada!")
    print(f"Produto: {produto[0]}")
    print(f"Quantidade: {quantidade:g} {produto[1]}")


def registrar_venda():
    conexao = conectar()

    titulo("Registrar venda")

    try:
        id_produto = int(input("ID do produto: "))
    except ValueError:
        print("\n[ERRO] Digite um ID numérico válido.")
        conexao.close()
        return

    produto = conexao.execute("""
        SELECT nome, unidade_medida, preco_venda, quantidade, ativo
        FROM produtos
        WHERE id = ?
    """, (id_produto,)).fetchone()

    if produto is None:
        print("\n[AVISO] Produto não encontrado.")
        conexao.close()
        return

    if produto[4] == 0:
        print("\n[AVISO] Não é possível vender um produto inativo.")
        conexao.close()
        return

    try:
        quantidade = float(input("Quantidade vendida: "))

        if not math.isfinite(quantidade) or quantidade <= 0:
            print("\n[ERRO] A quantidade deve ser um número positivo.")
            conexao.close()
            return

    except ValueError:
        print("\n[ERRO] Digite uma quantidade válida.")
        conexao.close()
        return

    if quantidade > produto[3]:
        print("\n[ERRO] Estoque insuficiente.")
        print(f"Estoque disponível: {produto[3]:g} {produto[1]}")
        conexao.close()
        return

    valor_total = quantidade * produto[2]

    if not math.isfinite(valor_total):
        print("\n[ERRO] O valor total da venda é inválido.")
        conexao.close()
        return

    try:
        conexao.execute(
            "UPDATE produtos SET quantidade = quantidade - ? WHERE id = ?",
            (quantidade, id_produto)
        )

        conexao.execute("""
            INSERT INTO movimentacoes
            (produto_id, tipo, quantidade, valor_unitario, valor_total)
            VALUES (?, 'venda', ?, ?, ?)
        """, (id_produto, quantidade, produto[2], valor_total))

        conexao.commit()

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"\n[ERRO] Não foi possível registrar a venda: {erro}")
        return

    finally:
        conexao.close()

    print("\n[SUCESSO] Venda registrada!")
    print(f"Produto: {produto[0]}")
    print(f"Quantidade: {quantidade:g} {produto[1]}")
    print(f"Preço unitário: R$ {produto[2]:.2f}")
    print(f"Valor total: R$ {valor_total:.2f}")


def registrar_perda():
    conexao = conectar()

    titulo("Registrar perda")

    try:
        id_produto = int(input("ID do produto: "))
    except ValueError:
        print("\n[ERRO] Digite um ID numérico válido.")
        conexao.close()
        return

    produto = conexao.execute("""
        SELECT nome, unidade_medida, quantidade, ativo
        FROM produtos
        WHERE id = ?
    """, (id_produto,)).fetchone()

    if produto is None:
        print("\n[AVISO] Produto não encontrado.")
        conexao.close()
        return

    if produto[3] == 0:
        print("\n[AVISO] Não é possível registrar perda de um produto inativo.")
        conexao.close()
        return

    try:
        quantidade = float(input("Quantidade perdida: "))

        if not math.isfinite(quantidade) or quantidade <= 0:
            print("\n[ERRO] A quantidade deve ser um número positivo.")
            conexao.close()
            return

    except ValueError:
        print("\n[ERRO] Digite uma quantidade válida.")
        conexao.close()
        return

    if quantidade > produto[2]:
        print("\n[ERRO] Estoque insuficiente.")
        print(f"Estoque disponível: {produto[2]:g} {produto[1]}")
        conexao.close()
        return

    motivo = input("Motivo da perda: ").strip()

    if not motivo:
        print("\n[ERRO] O motivo da perda é obrigatório.")
        conexao.close()
        return

    try:
        conexao.execute(
            "UPDATE produtos SET quantidade = quantidade - ? WHERE id = ?",
            (quantidade, id_produto)
        )

        conexao.execute("""
            INSERT INTO movimentacoes (produto_id, tipo, quantidade, observacao)
            VALUES (?, 'perda', ?, ?)
        """, (id_produto, quantidade, motivo))

        conexao.commit()

    except sqlite3.Error as erro:
        conexao.rollback()
        print(f"\n[ERRO] Não foi possível registrar a perda: {erro}")
        return

    finally:
        conexao.close()

    print("\n[SUCESSO] Perda registrada!")
    print(f"Produto: {produto[0]}")
    print(f"Quantidade: {quantidade:g} {produto[1]}")
    print(f"Motivo: {motivo}")


def listar_movimentacoes():
    conexao = conectar()

    titulo("Histórico de movimentações")

    movimentacoes = conexao.execute("""
        SELECT m.id, p.nome, m.tipo, m.quantidade,
               p.unidade_medida, m.valor_total, m.data, m.observacao
        FROM movimentacoes m
        JOIN produtos p ON p.id = m.produto_id
        ORDER BY m.data DESC, m.id DESC
    """).fetchall()

    conexao.close()

    if not movimentacoes:
        print("\nNenhuma movimentação registrada.")
        return

    for movimento in movimentacoes:
        print("\n" + "-" * 65)
        print(f" ID:          {movimento[0]}")
        print(f" Produto:     {movimento[1]}")
        print(f" Tipo:        {movimento[2].upper()}")
        print(f" Quantidade:  {movimento[3]:g} {movimento[4]}")

        if movimento[5] is not None:
            print(f" Valor total: R$ {movimento[5]:.2f}")

        print(f" Data:        {movimento[6]}")

        if movimento[7]:
            print(f" Observação:  {movimento[7]}")

    print("\n" + "-" * 65)


def buscar_movimentacoes():
    conexao = conectar()

    titulo("Buscar movimentações")

    try:
        id_produto = int(input("ID do produto: "))
    except ValueError:
        print("\n[ERRO] Digite um ID numérico válido.")
        conexao.close()
        return

    movimentacoes = conexao.execute("""
        SELECT m.id, p.nome, m.tipo, m.quantidade,
               p.unidade_medida, m.valor_total, m.data, m.observacao
        FROM movimentacoes m
        JOIN produtos p ON p.id = m.produto_id
        WHERE p.id = ?
        ORDER BY m.data DESC, m.id DESC
    """, (id_produto,)).fetchall()

    conexao.close()

    if not movimentacoes:
        print("\nNenhuma movimentação encontrada para esse produto.")
        return

    print(f"\nProduto: {movimentacoes[0][1]}")

    for movimento in movimentacoes:
        print("\n" + "-" * 65)
        print(f" ID:          {movimento[0]}")
        print(f" Tipo:        {movimento[2].upper()}")
        print(f" Quantidade:  {movimento[3]:g} {movimento[4]}")

        if movimento[5] is not None:
            print(f" Valor total: R$ {movimento[5]:.2f}")

        print(f" Data:        {movimento[6]}")

        if movimento[7]:
            print(f" Observação:  {movimento[7]}")

    print("\n" + "-" * 65)


def listar_estoque_baixo():
    conexao = conectar()

    titulo("Produtos com estoque baixo")

    produtos = conexao.execute("""
        SELECT id, nome, unidade_medida, quantidade, estoque_minimo
        FROM produtos
        WHERE ativo = 1 AND quantidade <= estoque_minimo
        ORDER BY quantidade ASC
    """).fetchall()

    conexao.close()

    if not produtos:
        print("\n[SUCESSO] Nenhum produto com estoque baixo.")
        return

    print(f"\n{'ID':<5} {'PRODUTO':<25} {'ESTOQUE':>15} {'MÍNIMO':>12}")
    print("-" * 65)

    for produto in produtos:
        print(
            f"{produto[0]:<5} "
            f"{produto[1]:<25} "
            f"{produto[3]:>9g} {produto[2]:<5} "
            f"{produto[4]:>9g}"
        )
