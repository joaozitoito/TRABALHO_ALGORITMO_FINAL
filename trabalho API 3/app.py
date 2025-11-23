import requests
import json
import datetime
import matplotlib.pyplot as plt
import pandas as pd
import sys

API = 'http://localhost:3000'

# ----------------- Helpers -----------------

def input_int(prompt, default=None):
    try:
        val = input(prompt)
        if val == '' and default is not None:
            return default
        return int(val)
    except:
        print('Entrada inválida, usando valor padrão.')
        return default

def pause():
    input('\nPressione Enter para continuar...')

# ----------------- CRUD Games -----------------

def list_games():
    r = requests.get(f"{API}/games")
    r.raise_for_status()
    games = r.json()
    print('\n=== Jogos ===')
    for g in games:
        print(f"ID:{g['id']} | {g['title']} | {g['genre']} | {g['platform']} | R${g['price']} | Ano:{g['release_year']} | Stock:{g['stock']}")
    return games

def create_game():
    print('\n=== Criar Jogo ===')
    title = input('Título: ')
    genre = input('Gênero: ')
    platform = input('Plataforma: ')
    price = float(input('Preço: '))
    release_year = int(input('Ano de lançamento: '))
    stock = int(input('Estoque: '))
    payload = {"title": title, "genre": genre, "platform": platform, "price": price, "release_year": release_year, "stock": stock}
    r = requests.post(f"{API}/games", json=payload)
    r.raise_for_status()
    print('Jogo criado com ID', r.json().get('id'))

def retrieve_game():
    id = input_int('ID do jogo: ')
    r = requests.get(f"{API}/games/{id}")
    if r.status_code == 200:
        g = r.json()
        print(json.dumps(g, indent=2, ensure_ascii=False))
    else:
        print('Jogo não encontrado.')

def update_game():
    id = input_int('ID do jogo a atualizar: ')
    r = requests.get(f"{API}/games/{id}")
    if r.status_code != 200:
        print('Jogo não encontrado.')
        return
    g = r.json()
    print('Deixe em branco para manter o valor atual.')
    title = input(f'Título [{g["title"]}]: ') or g['title']
    genre = input(f'Gênero [{g["genre"]}]: ') or g['genre']
    platform = input(f'Plataforma [{g["platform"]}]: ') or g['platform']
    price_input = input(f'Preço [{g["price"]}]: ')
    price = float(price_input) if price_input else g['price']
    year_input = input(f'Ano [{g["release_year"]}]: ')
    release_year = int(year_input) if year_input else g['release_year']
    stock_input = input(f'Estoque [{g["stock"]}]: ')
    stock = int(stock_input) if stock_input else g['stock']
    payload = {"title": title, "genre": genre, "platform": platform, "price": price, "release_year": release_year, "stock": stock}
    r = requests.put(f"{API}/games/{id}", json=payload)
    r.raise_for_status()
    print('Atualizado.')

def delete_game():
    id = input_int('ID do jogo a deletar: ')
    r = requests.delete(f"{API}/games/{id}")
    if r.status_code == 200:
        print('Deletado com sucesso.')
    else:
        print('Falha ao deletar ou não encontrado.')

# ----------------- CRUD Transactions (venda/review) -----------------

def list_transactions():
    r = requests.get(f"{API}/transactions")
    r.raise_for_status()
    trans = r.json()
    print('\n=== Transações ===')
    for t in trans:
        print(f"ID:{t['id']} | gameId:{t['gameId']} | type:{t['type']} | qty:{t['quantity']} | price:{t['price']} | rating:{t.get('rating')} | date:{t['date']}")
    return trans

def create_transaction():
    print('\n=== Criar Transação ===')
    gameId = int(input('ID do jogo: '))
    ttype = input('Tipo (sale/review): ')
    if ttype == 'sale':
        qty = int(input('Quantidade vendida: '))
        price = float(input('Preço total: '))
        payload = {"gameId": gameId, "type": "sale", "quantity": qty, "price": price, "rating": None, "comment": None, "date": datetime.date.today().isoformat()}
        # reduzir estoque
        g = requests.get(f"{API}/games/{gameId}")
        if g.status_code == 200:
            gjson = g.json()
            new_stock = max(0, gjson.get('stock', 0) - qty)
            requests.patch(f"{API}/games/{gameId}", json={"stock": new_stock})
    else:
        rating = int(input('Nota (1-5): '))
        comment = input('Comentário: ')
        payload = {"gameId": gameId, "type": "review", "quantity": 0, "price": 0, "rating": rating, "comment": comment, "date": datetime.date.today().isoformat()}
    r = requests.post(f"{API}/transactions", json=payload)
    r.raise_for_status()
    print('Transação criada com ID', r.json().get('id'))

def retrieve_transaction():
    id = input_int('ID da transação: ')
    r = requests.get(f"{API}/transactions/{id}")
    if r.status_code == 200:
        print(json.dumps(r.json(), indent=2, ensure_ascii=False))
    else:
        print('Não encontrada.')

def update_transaction():
    id = input_int('ID da transação a atualizar: ')
    r = requests.get(f"{API}/transactions/{id}")
    if r.status_code != 200:
        print('Transação não encontrada.')
        return
    t = r.json()
    print('Deixe em branco para manter o valor atual.')
    comment = input(f'Comentário [{t.get("comment")}]: ') or t.get('comment')
    rating_in = input(f'Nota [{t.get("rating")}]: ')
    rating = int(rating_in) if rating_in else t.get('rating')
    payload = {**t, 'comment': comment, 'rating': rating}
    r = requests.put(f"{API}/transactions/{id}", json=payload)
    r.raise_for_status()
    print('Transação atualizada.')

def delete_transaction():
    id = input_int('ID da transação a deletar: ')
    r = requests.delete(f"{API}/transactions/{id}")
    if r.status_code == 200:
        print('Deletado.')
    else:
        print('Falha ou não encontrado.')

# ----------------- Pesquisa Avançada -----------------

def advanced_search_games():
    print('\n=== Pesquisa Avançada de Jogos ===')
    print('Forneça filtros (deixe em branco para ignorar):')
    title = input('Título (substring): ')
    genre = input('Gênero: ')
    platform = input('Plataforma: ')
    year_min = input('Ano mínimo: ')
    year_max = input('Ano máximo: ')
    params = {}
    if title: params['title_like'] = title
    if genre: params['genre'] = genre
    if platform: params['platform'] = platform
    if year_min: params['release_year_gte'] = year_min
    if year_max: params['release_year_lte'] = year_max
    r = requests.get(f"{API}/games", params=params)
    r.raise_for_status()
    results = r.json()
    print(f"\nResultados ({len(results)}):")
    for g in results:
        print(f"ID:{g['id']} | {g['title']} | {g['genre']} | {g['platform']} | R${g['price']} | Ano:{g['release_year']}")

# ----------------- Gráficos -----------------

def plot_games_by_genre():
    r = requests.get(f"{API}/games")
    r.raise_for_status()
    games = r.json()
    df = pd.DataFrame(games)
    if df.empty:
        print('Sem jogos para plotar.')
        return
    grp = df.groupby('genre').size()
    plt.figure()
    grp.plot(kind='bar')
    plt.title('Número de jogos por gênero')
    plt.xlabel('Gênero')
    plt.ylabel('Quantidade')
    plt.tight_layout()
    plt.show()

def plot_sales_by_month():
    r = requests.get(f"{API}/transactions")
    r.raise_for_status()
    trans = r.json()
    df = pd.DataFrame(trans)
    if df.empty:
        print('Sem transações para plotar.')
        return
    sales = df[df['type'] == 'sale'].copy()
    if sales.empty:
        print('Sem vendas para plotar.')
        return
    sales['date'] = pd.to_datetime(sales['date'])
    sales['month'] = sales['date'].dt.to_period('M').astype(str)
    grp = sales.groupby('month')['price'].sum()
    plt.figure()
    grp.plot(kind='bar')
    plt.title('Vendas por mês (valor total)')
    plt.xlabel('Mês')
    plt.ylabel('Valor (R$)')
    plt.tight_layout()
    plt.show()

# ----------------- Menu -----------------

def main_menu():
    while True:
        print('\n=== Menu Principal ===')
        print('1) Jogos')
        print('2) Transações')
        print('3) Pesquisa avançada')
        print('4) Gráfico: jogos por gênero')
        print('5) Gráfico: vendas por mês')
        print('0) Sair')
        opt = input('Opção: ')
        if opt == '1':
            games_menu()
        elif opt == '2':
            transactions_menu()
        elif opt == '3':
            advanced_search_games(); pause()
        elif opt == '4':
            plot_games_by_genre(); pause()
        elif opt == '5':
            plot_sales_by_month(); pause()
        elif opt == '0':
            print('Saindo...')
            sys.exit(0)
        else:
            print('Opção inválida.')

def games_menu():
    while True:
        print('\n--- Jogos ---')
        print('1) Listar')
        print('2) Criar')
        print('3) Recuperar (por id)')
        print('4) Atualizar')
        print('5) Deletar')
        print('0) Voltar')
        opt = input('Opção: ')
        if opt == '1':
            list_games(); pause()
        elif opt == '2':
            create_game(); pause()
        elif opt == '3':
            retrieve_game(); pause()
        elif opt == '4':
            update_game(); pause()
        elif opt == '5':
            delete_game(); pause()
        elif opt == '0':
            return
        else:
            print('Inválido')

def transactions_menu():
    while True:
        print('\n--- Transações ---')
        print('1) Listar')
        print('2) Criar')
        print('3) Recuperar')
        print('4) Atualizar')
        print('5) Deletar')
        print('0) Voltar')
        opt = input('Opção: ')
        if opt == '1':
            list_transactions(); pause()
        elif opt == '2':
            create_transaction(); pause()
        elif opt == '3':
            retrieve_transaction(); pause()
        elif opt == '4':
            update_transaction(); pause()
        elif opt == '5':
            delete_transaction(); pause()
        elif opt == '0':
            return
        else:
            print('Inválido')

if __name__ == '__main__':
    print('Aplicação de exemplo para o Trabalho #3 - Tema: Jogos')
    main_menu()