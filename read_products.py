from dataclasses import dataclass
from typing import List, Optional
import csv
import argparse
import os
import sys


@dataclass
class Product:
	id: str
	nome: str
	quantidade_estoque: str
	preco: float


def _to_float(s: str) -> float:
	if s is None:
		return 0.0
	s = str(s).strip()
	if s == "":
		return 0.0
	# remover símbolos comuns e aceitar vírgula como decimal
	for ch in ['R$', '$', '€']:
		s = s.replace(ch, '')
	s = s.replace(' ', '')
	s = s.replace(',', '.')
	try:
		return float(s)
	except ValueError:
		return 0.0


def read_products(path: str) -> List[Product]:
	path = os.path.abspath(path)
	if not os.path.exists(path):
		raise FileNotFoundError(f"Arquivo não encontrado: {path}")

	products: List[Product] = []
	if os.path.getsize(path) == 0:
		return products

	with open(path, newline='', encoding='utf-8') as f:
		reader = csv.DictReader(f)
		if reader.fieldnames:
			# normalizar nomes de colunas para facilitar busca
			headers = [h.lower().strip() for h in reader.fieldnames]
			for row in reader:
				# buscar por chaves comuns
				pid = ''
				nome = ''
				qtd = ''
				preco = 0.0

				# id
				for key in ('id', 'codigo', 'cod', 'code'):
					if key in headers:
						pid = row.get(reader.fieldnames[headers.index(key)], '')
						break

				# nome
				for key in ('nome', 'descricao', 'descrição', 'produto'):
					if key in headers:
						nome = row.get(reader.fieldnames[headers.index(key)], '')
						break

				# quantidade_estoque (pode ser texto como '5.0kg')
				for key in ('quantidade_estoque', 'quantidade', 'qtd', 'estoque'):
					if key in headers:
						qtd = row.get(reader.fieldnames[headers.index(key)], '')
						break

				# preco
				for key in ('preco', 'preço', 'price', 'valor'):
					if key in headers:
						preco = _to_float(row.get(reader.fieldnames[headers.index(key)], '0'))
						break

				# Fallbacks: se nenhuma coluna encontrada, tentar campos diretos
				if pid == '':
					pid = row.get('id', '') or row.get('ID', '') or ''
				if nome == '':
					# tentar primeira coluna existente
					first_key = reader.fieldnames[0] if reader.fieldnames else None
					if first_key:
						nome = row.get(first_key, '')

				products.append(Product(id=str(pid).strip(), nome=str(nome).strip(), quantidade_estoque=str(qtd).strip(), preco=preco))
			return products

		# se não há cabeçalho, usar leitura simples
		f.seek(0)
		r2 = csv.reader(f)
		for row in r2:
			if len(row) == 0:
				continue
			if len(row) == 1:
				products.append(Product(id=row[0], nome=row[0], quantidade_estoque='', preco=0.0))
			elif len(row) == 2:
				products.append(Product(id=row[0], nome=row[1], quantidade_estoque='', preco=_to_float(row[1])))
			elif len(row) == 3:
				products.append(Product(id=row[0], nome=row[1], quantidade_estoque=row[2], preco=0.0))
			else:
				products.append(Product(id=row[0], nome=row[1], quantidade_estoque=row[2], preco=_to_float(row[3])))

	return products


def resumo(produtos: List[Product]) -> None:
	contador = len(produtos)
	soma_preco = sum(p.preco for p in produtos)
	preco_medio = (soma_preco / contador) if contador else 0.0
	print(f"Produtos carregados: {contador}")
	print(f"Soma dos preços (não considera quantidade física): R$ {soma_preco:.2f}")
	print(f"Preço médio por produto: R$ {preco_medio:.2f}")


def listar(produtos: List[Product], n: int) -> None:
	for i, p in enumerate(produtos[:n], start=1):
		print(f"{i}. id={p.id} | nome={p.nome} | quantidade_estoque={p.quantidade_estoque} | preco=R$ {p.preco:.2f}")


def buscar_por_id(produtos: List[Product], pid: str) -> Optional[Product]:
	for p in produtos:
		if str(p.id).strip() == str(pid).strip():
			return p
	return None


def buscar_por_nome(produtos: List[Product], termo: str) -> List[Product]:
	s = termo.lower()
	return [p for p in produtos if s in p.nome.lower()]


def main():
	parser = argparse.ArgumentParser(description='Abrir o caixa: ler CSV de produtos e permitir operações simples.')
	parser.add_argument('-f', '--arquivo', default='produtos.csv', help='Caminho para o CSV (padrão: produtos.csv)')
	parser.add_argument('--resumo', action='store_true', help='Imprimir resumo do caixa')
	parser.add_argument('--listar', type=int, metavar='N', help='Listar os primeiros N produtos')
	parser.add_argument('--buscar-id', help='Buscar produto por id')
	parser.add_argument('--buscar-nome', help='Buscar produto por nome (substring)')

	args = parser.parse_args()

	try:
		produtos = read_products(args.arquivo)
	except FileNotFoundError as e:
		print(e)
		sys.exit(1)

	if not produtos:
		print(f"Nenhum produto encontrado em: {os.path.abspath(args.arquivo)}")
		return

	if args.resumo:
		resumo(produtos)

	if args.listar:
		listar(produtos, args.listar)

	if args.buscar_id:
		p = buscar_por_id(produtos, args.buscar_id)
		if p:
			print(f"Encontrado: id={p.id} | nome={p.nome} | quantidade_estoque={p.quantidade_estoque} | preco=R$ {p.preco:.2f}")
		else:
			print(f"Produto com id={args.buscar_id} não encontrado")

	if args.buscar_nome:
		encontrados = buscar_por_nome(produtos, args.buscar_nome)
		if encontrados:
			for p in encontrados:
				print(f"id={p.id} | nome={p.nome} | quantidade_estoque={p.quantidade_estoque} | preco=R$ {p.preco:.2f}")
		else:
			print(f"Nenhum produto com nome contendo '{args.buscar_nome}' encontrado")


if __name__ == '__main__':
	main()

