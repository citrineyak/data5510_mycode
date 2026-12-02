import networkx as nx
import itertools as it
import requests

coin_tickers = {

    "ripple": "xrp",
    "cardano": "ada",
    "bitcoin-cash": "bch",
    "eos": "eos",
    "litecoin": "ltc",
    "ethereum": "eth",
    "bitcoin": "btc"
    }

url = "https://api.coingecko.com/api/v3/simple/price"

def get_exchange_rates():
    # This is getting the latest exchange rates for the coins
    query_params = {
        "ids": ','.join(coin_tickers.keys()),
        "vs_currencies": ','.join(coin_tickers.values()),
    }
    response = requests.get(url, params=query_params, timeout=30)
    response.raise_for_status()
    return response.json()

def make_graph(exchange_rates):
    # Creating the graph. One node per ticker, one weighted edge per pair.
    g = nx.DiGraph()
    weighted_edge = []

    for coin_id, rates in exchange_rates.items():
        from_ticker = coin_tickers[coin_id]
        for to_ticker, rate in rates.items():
            if from_ticker == to_ticker:
                continue
            weighted_edge.append((from_ticker, to_ticker, rate))
    g.add_weighted_edges_from(weighted_edge)
    return g

def calc_path_weight(graph, path):
    # Multiply the edge weights along a path and return the result

    weight = 1.0
    for n_from, n_to in zip(path, path[1:]):
        weight *= graph[n_from][n_to]['weight']
    return weight

def find_dif(graph):
    # This will find the arbitrage between every pair of coins. It returns the smallest and greatest path.

    
    smallest_factor = None
    smallest_path = None
    greatest_factor = None
    greatest_path = None
    

    for node_1, node_2 in it.combinations(sorted(graph.nodes), 2):
        print(f'paths from {node_1} to {node_2}')

        for forward_path in nx.all_simple_paths(graph, node_1, node_2):
            reverse_path = list(reversed(forward_path))
            if not nx.is_path(graph, reverse_path):
                continue

            forward_weight = calc_path_weight(graph, forward_path)
            reverse_weight = calc_path_weight(graph, reverse_path)
            weight_factor = forward_weight*reverse_weight

            print(forward_path, forward_weight)
            print(reverse_path, reverse_weight)
            print(weight_factor)
            print()

            if smallest_factor is None or weight_factor < smallest_factor:
                smallest_factor = weight_factor
                smallest_path = (forward_path, reverse_path)
            if greatest_factor is None or weight_factor > greatest_factor:
                greatest_factor = weight_factor
                greatest_path = (forward_path, reverse_path)

    return smallest_factor, smallest_path, greatest_factor, greatest_path

def main():
    # main function to call the other functions. Gets the exchange rates, makes graphs from those rates, and then finds the greatest and smallest paths for those coins
    rates = get_exchange_rates()
    g = make_graph(rates)

    smallest_factor, smallest_path, greatest_factor, greatest_path = find_dif(g)

    print('Smallest Paths weight factor: ', smallest_factor)
    print('Paths: ', smallest_path[0], smallest_path[1])
    print('Greatest Paths weight factor: ', greatest_factor)
    print('Paths: ', greatest_path[0], greatest_path[1])

# Time to call main
if __name__ == "__main__":
    main()
