# Leitor de produtos (CSV)

Exemplo simples para carregar um arquivo CSV de produtos em uma lista em Python e simular abrir o caixa.

Arquivos:
- `read_products.py` - script principal que lê o CSV e fornece operações básicas (sumário, busca, listagem).
- `produtos.csv` - CSV de exemplo com colunas `id,nome,preco,quantidade`.
- `produtos.csv` - seu arquivo alvo (a workspace atual tem este arquivo, mas pode estar vazio).

Como usar (PowerShell):

1. Garanta que você tem Python 3 instalado.
2. Abra PowerShell no diretório `c:\Users\marcos.carmo\Downloads\pb25t3`.
3. Execute exemplos:

```powershell
# Mostrar resumo do arquivo de exemplo
python .\read_products.py -f .\produtos_exemplo.csv --summary

# Listar os 3 primeiros produtos
python .\read_products.py -f .\produtos_exemplo.csv --list 3

# Buscar por id
python .\read_products.py -f .\produtos_exemplo.csv --search-id 2

# Buscar por nome (substring)
python .\read_products.py -f .\produtos_exemplo.csv --search-name arroz
```

Se `produtos.csv` estiver vazio, copie `produtos_exemplo.csv` para `produtos.csv` ou edite-o conforme necessário.
