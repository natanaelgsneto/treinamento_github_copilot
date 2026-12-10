from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, PositiveInt


class StatusPedido(str, Enum):
    recebido = "recebido"
    pago = "pago"
    enviado = "enviado"
    entregue = "entregue"


class Cliente(BaseModel):
    id: int
    nome: str = Field(min_length=1)
    email: str


class ItemPedido(BaseModel):
    produto: str = Field(min_length=1)
    quantidade: PositiveInt
    preco: float = Field(gt=0)


class Pedido(BaseModel):
    id: int
    cliente: Cliente
    itens: list[ItemPedido]
    status: StatusPedido = StatusPedido.recebido
    data_criacao: datetime = Field(default_factory=datetime.now)


pedido = Pedido(
    id=1001,
    cliente={
        "id": 7,
        "nome": "Ana Silva",
        "email": "ana@example.com",
    },
    itens=[
        {"produto": "Teclado", "quantidade": 1, "preco": 249.90},
        {"produto": "Mouse", "quantidade": 2, "preco": 89.90},
    ],
)

print(pedido.model_dump(mode="json"))
