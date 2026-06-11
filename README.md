# Fakedata API

API REST desenvolvida com FastAPI e PostgreSQL para geração e consulta de dados fictícios de clientes e compras, com foco em boas práticas de segurança na exposição de dados sensíveis.

## Tecnologias

- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- Docker / Docker Compose
- Poetry

## Estrutura do Projeto

```
.
├── cloudrun_fastapi/
│   ├── api_models.py         # Modelos Pydantic
│   ├── database_client.py    # Conexão com o banco
│   ├── database_models.py    # Modelos ORM (Customer, Purchase)
│   └── app.py                # Endpoints da API
├── database/
│   ├── create_tables.py      # Criação das tabelas
│   └── populate_tables.py    # População com dados fictícios
├── docker-compose.yml
├── DockerFile
└── README.md
```

## Banco de Dados

### Tabela `customers`

| Coluna        | Tipo         | Descrição                        |
|---------------|--------------|----------------------------------|
| cd_customer   | String(256)  | PK — CPF criptografado (SHA-256) |
| nm_customer   | String(135)  | Nome do cliente                  |
| st_email      | String(135)  | E-mail                           |
| st_phone      | String(135)  | Telefone                         |
| sg_state      | String(2)    | UF                               |
| dt_birth      | Date         | Data de nascimento               |

### Tabela `purchases`

| Coluna        | Tipo         | Descrição                                          |
|---------------|--------------|----------------------------------------------------|
| cd_purchase   | String(256)  | PK — UUID da compra                                |
| cd_customer   | String(256)  | FK → customers.cd_customer                         |
| dt_purchase   | Date         | Data da compra                                     |
| nm_product    | String(255)  | Nome do produto                                    |
| qt_items      | Integer      | Quantidade de itens                                |
| vl_unit_price | Numeric(10,2)| Preço unitário                                     |
| vl_freight    | Numeric(10,2)| Valor do frete                                     |
| vl_total      | Numeric(10,2)| Total = (qt_items × vl_unit_price) + vl_freight    |

As duas tabelas são consistentes entre si: toda compra referencia um cliente existente na tabela `customers`.

## Como Rodar

### Pré-requisitos

- Docker e Docker Compose instalados

### Subindo o ambiente

```bash
docker-compose up --build
```

### Criando as tabelas

```bash
poetry run python database/create_tables.py
```

### Populando os dados

```bash
poetry run python database/populate_tables.py
```

Serão inseridos 100 clientes e 300 compras fictícias geradas com a biblioteca Faker (pt_BR).

## Endpoints

### `GET /health_check`

Verifica se a API está ativa.

**Resposta:**
```json
{ "message": "API Activated!" }
```

---

### `GET /customers`

Busca os dados de um cliente. O `cd_customer` é um CPF criptografado e por ser um dado sensível é passado via **header** da requisição.

**Header:**
```
cd-customer: <hash_sha256_do_cpf>
```

**Exemplo:**
```bash
curl -X GET http://localhost:8080/customers \
  -H "cd-customer: a29a77af164a946a8a28979377272fa35d9119b5b55c8e0698ef03c9f7fdcb5a"
```

---

### `GET /customers/revenue/total`

Retorna o faturamento total de um cliente, calculado como a soma de `qt_items × vl_unit_price` de todas as suas compras (sem incluir frete). O `cd_customer` também é passado via **header**.

**Header:**
```
cd-customer: <hash_sha256_do_cpf>
```

**Exemplo:**
```bash
curl -X GET http://localhost:8080/customers/revenue/total \
  -H "cd-customer: a29a77af164a946a8a28979377272fa35d9119b5b55c8e0698ef03c9f7fdcb5a"
```

**Resposta:**
```json
{
  "cd_customer": "a29a77af...",
  "nm_customer": "Olivia da Conceição",
  "total_revenue": 13734679.76
}
```

---

# Tarefa 1: Evolução

## Enunciado

> Sugerimos você gerar uma segunda tabela fictícia, como simular possíveis compras efetuados pelos clientes que foram gerados no fluxo inicial. Para a tabela é esperado conter informações como o cd_customer, data em que o cliente fez a compra, nome do produto envolvido, quantos itens, valor unitário do produto, valor do frete e valor total da compra [(quantidade de itens x preço unitário) + frete]. As duas tabelas fictícias devem fazer sentido em conjunto, ou seja, na tabela compras teremos apenas clientes que estão na tabela de consumidores. Então considere isso no seu fluxo de população da tabela. Crie um método que por meio da passagem do cd_customer via header seja retornado o faturamento total referente aquele cliente, isto é, a soma de todas as compras que o cliente fez (sem incluir frete).

## Como foi resolvido

### 1. Nova tabela `purchases`

Foi criada a tabela `purchases` em `create_tables.py` com todos os campos solicitados. A coluna `vl_total` é calculada no momento da inserção como `(qt_items × vl_unit_price) + vl_freight`. A tabela possui uma FK para `customers.cd_customer`, garantindo integridade referencial.

### 2. População consistente

Em `populate_tables.py`, a função `insert_data` foi estendida para suportar a tabela `purchases`. Antes de inserir qualquer compra, o script busca todos os `cd_customer` existentes na tabela `customers` e sorteia aleatoriamente entre eles — garantindo que nenhuma compra referencie um cliente inexistente.

### 3. Model ORM `Purchase`

Em `database_models.py` foi adicionada a classe `Purchase` seguindo o mesmo padrão da classe `Customer` já existente.

### 4. Endpoint de faturamento via header

Em `app.py` foi adicionado o endpoint `GET /customers/revenue/total`. O `cd_customer` é recebido via header por se tratar de um CPF criptografado — dado sensível que não deve ser exposto na URL (onde ficaria visível em logs, histórico do browser e ferramentas de monitoramento).

O cálculo do faturamento usa `SUM(qt_items × vl_unit_price)`, excluindo o frete conforme solicitado.

### 5. Refatoração do endpoint `/customers`

O endpoint de busca de cliente também foi refatorado para receber o `cd_customer` via header pelo mesmo motivo de segurança, saindo de `GET /customers/{cd_customer}` para `GET /customers` com header.
