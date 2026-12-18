"""Nucleo de comandos da Loja WhatsApp.

Principio (docs/ARQUITETURA.md): WhatsApp, painel, CLI e agente chamam os
mesmos comandos estruturados. Este prototipo e em memoria para provar as
regras antes do canal e do banco: idempotencia, reserva com prazo e baixa
somente apos confirmacao de pagamento.
"""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field


class ErroNegocio(Exception):
    pass


@dataclass
class Produto:
    id: str
    nome: str
    preco_centavos: int
    estoque_fisico: int


@dataclass
class Reserva:
    pedido_id: str
    itens: dict[str, int]
    expira_em: float
    ativa: bool = True


@dataclass
class Pedido:
    id: str
    itens: dict[str, int]
    total_centavos: int
    estado: str = "aguardando_pagamento"  # pago | cancelado | expirado
    historico: list[str] = field(default_factory=list)


class Loja:
    def __init__(self, prazo_reserva_segundos: float = 900) -> None:
        self.produtos: dict[str, Produto] = {}
        self.pedidos: dict[str, Pedido] = {}
        self.reservas: dict[str, Reserva] = {}
        self._idempotencia: dict[str, str] = {}  # chave -> pedido_id
        self.prazo_reserva = prazo_reserva_segundos

    # --- catalogo -----------------------------------------------------
    def cadastrar_produto(self, nome: str, preco_centavos: int, estoque: int) -> Produto:
        produto = Produto(id=uuid.uuid4().hex[:8], nome=nome,
                          preco_centavos=preco_centavos, estoque_fisico=estoque)
        self.produtos[produto.id] = produto
        return produto

    def estoque_disponivel(self, produto_id: str) -> int:
        self._expirar_reservas()
        produto = self.produtos[produto_id]
        reservado = sum(r.itens.get(produto_id, 0)
                        for r in self.reservas.values() if r.ativa)
        return produto.estoque_fisico - reservado

    # --- pedido -------------------------------------------------------
    def criar_pedido(self, itens: dict[str, int], chave_idempotencia: str) -> Pedido:
        if chave_idempotencia in self._idempotencia:
            return self.pedidos[self._idempotencia[chave_idempotencia]]
        for produto_id, qtd in itens.items():
            if qtd <= 0:
                raise ErroNegocio("quantidade invalida")
            if self.estoque_disponivel(produto_id) < qtd:
                raise ErroNegocio(f"estoque insuficiente: {produto_id}")
        total = sum(self.produtos[p].preco_centavos * q for p, q in itens.items())
        pedido = Pedido(id=uuid.uuid4().hex[:8], itens=dict(itens),
                        total_centavos=total)
        pedido.historico.append("criado: aguardando_pagamento")
        self.pedidos[pedido.id] = pedido
        self.reservas[pedido.id] = Reserva(
            pedido_id=pedido.id, itens=dict(itens),
            expira_em=time.monotonic() + self.prazo_reserva)
        self._idempotencia[chave_idempotencia] = pedido.id
        return pedido

    def confirmar_pagamento(self, pedido_id: str) -> Pedido:
        """Chamado somente pelo webhook do provedor. Repeticao e inofensiva."""
        pedido = self.pedidos[pedido_id]
        if pedido.estado == "pago":
            return pedido
        if pedido.estado != "aguardando_pagamento":
            raise ErroNegocio(f"pedido {pedido.estado} nao pode ser pago")
        reserva = self.reservas[pedido_id]
        for produto_id, qtd in pedido.itens.items():
            produto = self.produtos[produto_id]
            if produto.estoque_fisico < qtd:
                raise ErroNegocio("estoque fisico insuficiente na baixa")
            produto.estoque_fisico -= qtd
        reserva.ativa = False
        pedido.estado = "pago"
        pedido.historico.append("pagamento confirmado: estoque baixado")
        return pedido

    def cancelar_pedido(self, pedido_id: str) -> Pedido:
        pedido = self.pedidos[pedido_id]
        if pedido.estado == "pago":
            raise ErroNegocio("pedido pago nao cancela por aqui")
        pedido.estado = "cancelado"
        self.reservas[pedido_id].ativa = False
        pedido.historico.append("cancelado: reserva liberada")
        return pedido

    def _expirar_reservas(self) -> None:
        agora = time.monotonic()
        for reserva in self.reservas.values():
            if reserva.ativa and reserva.expira_em <= agora:
                reserva.ativa = False
                pedido = self.pedidos[reserva.pedido_id]
                if pedido.estado == "aguardando_pagamento":
                    pedido.estado = "expirado"
                    pedido.historico.append("reserva expirada sem pagamento")
