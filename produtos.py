
import math
from database import conectar


def titulo(texto):
    print("\n" + "=" * 55)
    print(f" {texto.upper()}")
    print("=" * 55)


def cadastrar_produto():
    conexao = conectar()

    titulo("Cadastro de produto")

    nome = input("Nome do produto: ").strip()
    unidade_medida = input("Unidade de medida (kg, unidade, maço): ").strip()

    if not nome or not unidade_medida:
        print("\n[AVISO] Nome e unidade de medida são obrigatórios.")
        conexao.close()
        return

    try:
        preco_venda = float(input("Preço de venda: "))
        estoque_minimo = float(input("Estoque mínimo: "))

        if not math.isfinite(preco_venda) or not math.isfinite(estoque_minimo):
            print("\n[ERRO] Digite valores numéricos válidos.")
            conexao.close()
            return

        if preco_venda <= 0 or estoque_minimo < 0:
            print("\n[ERRO] Preço deve ser positivo e estoque mínimo não pode ser negativo.")
            conexao.close()
            return

    except ValueError:
        print("\n[ERRO] Digite apenas valores numéricos.")
        conexao.close()
        return

    conexao.execute("""
        INSERT INTO produtos (nome, unidade_medida, preco_venda, estoque_minimo)
        VALUES (?, ?, ?, ?)
    """, (nome, unidade_medida, preco_venda, estoque_minimo))

    conexao.commit()
    conexao.close()

    print("\n[SUCESSO] Produto cadastrado!")
    print(f"Produto: {nome}")
    print(f"Preço: R$ {preco_venda:.2f}")
    print(f"Estoque mínimo: {estoque_minimo:g} {unidade_medida}")


def listar_produtos():
    conexao = conectar()

    titulo("Produtos ativos")

    produtos = conexao.execute("""
        SELECT id, nome, unidade_medida, preco_venda, quantidade, estoque_minimo
        FROM produtos
        WHERE ativo = 1
        ORDER BY nome
    """).fetchall()

    conexao.close()

    if not produtos:
        print("\nNenhum produto ativo cadastrado.")
        return

    print(f"\n{'ID':<5} {'PRODUTO':<20} {'PREÇO':>12} {'ESTOQUE':>12} {'MÍNIMO':>12}")
    print("-" * 65)

    for produto in produtos:
        print(
            f"{produto[0]:<5} "
            f"{produto[1]:<20} "
            f"R$ {produto[3]:>8.2f} "
            f"{produto[4]:>9g} {produto[2]:<3} "
            f"{produto[5]:>9g}"
        )


def listar_produtos_inativos():
    conexao = conectar()

    titulo("Produtos inativos")

    produtos = conexao.execute("""
        SELECT id, nome, unidade_medida, preco_venda, quantidade
        FROM produtos
        WHERE ativo = 0
        ORDER BY nome
    """).fetchall()

    conexao.close()

    if not produtos:
        print("\nNenhum produto inativo cadastrado.")
        return

    print(f"\n{'ID':<5} {'PRODUTO':<25} {'PREÇO':>12} {'ESTOQUE':>15}")
    print("-" * 60)

    for produto in produtos:
        print(
            f"{produto[0]:<5} "
            f"{produto[1]:<25} "
            f"R$ {produto[3]:>8.2f} "
            f"{produto[4]:>9g} {produto[2]}"
        )


def buscar_produto():
    conexao = conectar()

    titulo("Buscar produto")

    try:
        id_produto = int(input("Digite o ID do produto: "))
    except ValueError:
        print("\n[ERRO] Digite um ID numérico válido.")
        conexao.close()
        return

    produto = conexao.execute("""
        SELECT id, nome, unidade_medida, preco_venda,
               quantidade, estoque_minimo, ativo
        FROM produtos
        WHERE id = ?
    """, (id_produto,)).fetchone()

    conexao.close()

    if produto is None:
        print("\n[AVISO] Produto não encontrado.")
        return

    status = "ATIVO" if produto[6] == 1 else "INATIVO"

    print("\n" + "-" * 45)
    print(f" ID:             {produto[0]}")
    print(f" Nome:           {produto[1]}")
    print(f" Unidade:        {produto[2]}")
    print(f" Preço:          R$ {produto[3]:.2f}")
    print(f" Estoque:        {produto[4]:g} {produto[2]}")
    print(f" Estoque mínimo: {produto[5]:g} {produto[2]}")
    print(f" Status:         {status}")
    print("-" * 45)


def atualizar_produto():
    conexao = conectar()

    titulo("Atualizar produto")

    try:
        id_produto = int(input("Digite o ID do produto: "))
    except ValueError:
        print("\n[ERRO] Digite um ID numérico válido.")
        conexao.close()
        return

    produto = conexao.execute(
        "SELECT id, nome, ativo FROM produtos WHERE id = ?",
        (id_produto,)
    ).fetchone()

    if produto is None:
        print("\n[AVISO] Produto não encontrado.")
        conexao.close()
        return

    print(f"\nProduto selecionado: {produto[1]}")
    print(f"Status atual: {'ATIVO' if produto[2] == 1 else 'INATIVO'}")

    print("\nO que deseja atualizar?")
    print("1 - Alterar preço")
    print("2 - Alterar estoque mínimo")
    print("3 - Desativar produto")
    print("4 - Reativar produto")

    opcao = input("\nEscolha uma opção: ")

    if opcao == "1":
        try:
            novo_preco = float(input("Novo preço: "))

            if not math.isfinite(novo_preco) or novo_preco <= 0:
                print("\n[ERRO] O preço deve ser um número positivo.")
                conexao.close()
                return

        except ValueError:
            print("\n[ERRO] Digite um preço válido.")
            conexao.close()
            return

        conexao.execute(
            "UPDATE produtos SET preco_venda = ? WHERE id = ?",
            (novo_preco, id_produto)
        )

    elif opcao == "2":
        try:
            novo_minimo = float(input("Novo estoque mínimo: "))

            if not math.isfinite(novo_minimo) or novo_minimo < 0:
                print("\n[ERRO] O estoque mínimo não pode ser negativo.")
                conexao.close()
                return

        except ValueError:
            print("\n[ERRO] Digite um valor válido.")
            conexao.close()
            return

        conexao.execute(
            "UPDATE produtos SET estoque_minimo = ? WHERE id = ?",
            (novo_minimo, id_produto)
        )

    elif opcao == "3":
        conexao.execute(
            "UPDATE produtos SET ativo = 0 WHERE id = ?",
            (id_produto,)
        )

    elif opcao == "4":
        conexao.execute(
            "UPDATE produtos SET ativo = 1 WHERE id = ?",
            (id_produto,)
        )

    else:
        print("\n[ERRO] Opção inválida.")
        conexao.close()
        return

    conexao.commit()
    conexao.close()

    print("\n[SUCESSO] Produto atualizado!")
