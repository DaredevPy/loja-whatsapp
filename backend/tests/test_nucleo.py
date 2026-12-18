import time

import pytest

from app.nucleo import ErroNegocio, Loja


def loja_com_caneca(estoque=1, prazo=900):
    loja = Loja(prazo_reserva_segundos=prazo)
    caneca = loja.cadastrar_produto("Caneca personalizada", 4990, estoque)
    return loja, caneca


def test_fluxo_feliz_baixa_estoque_apos_pagamento():
    loja, caneca = loja_com_caneca(estoque=2)
    pedido = loja.criar_pedido({caneca.id: 1}, "msg-1")
    assert pedido.estado == "aguardando_pagamento"
    assert loja.produtos[caneca.id].estoque_fisico == 2  # reserva nao baixa
    assert loja.estoque_disponivel(caneca.id) == 1
    loja.confirmar_pagamento(pedido.id)
    assert pedido.estado == "pago"
    assert loja.produtos[caneca.id].estoque_fisico == 1


def test_mensagem_repetida_nao_duplica_pedido():
    loja, caneca = loja_com_caneca()
    p1 = loja.criar_pedido({caneca.id: 1}, "msg-1")
    p2 = loja.criar_pedido({caneca.id: 1}, "msg-1")
    assert p1.id == p2.id
    assert len(loja.pedidos) == 1


def test_webhook_repetido_nao_baixa_duas_vezes():
    loja, caneca = loja_com_caneca(estoque=3)
    pedido = loja.criar_pedido({caneca.id: 1}, "msg-1")
    loja.confirmar_pagamento(pedido.id)
    loja.confirmar_pagamento(pedido.id)
    assert loja.produtos[caneca.id].estoque_fisico == 2


def test_ultimo_item_dois_clientes_um_vence():
    loja, caneca = loja_com_caneca(estoque=1)
    loja.criar_pedido({caneca.id: 1}, "cliente-a")
    with pytest.raises(ErroNegocio):
        loja.criar_pedido({caneca.id: 1}, "cliente-b")


def test_reserva_expira_e_libera_estoque():
    loja, caneca = loja_com_caneca(estoque=1, prazo=0.01)
    pedido = loja.criar_pedido({caneca.id: 1}, "msg-1")
    time.sleep(0.02)
    assert loja.estoque_disponivel(caneca.id) == 1
    assert pedido.estado == "expirado"
    with pytest.raises(ErroNegocio):
        loja.confirmar_pagamento(pedido.id)
