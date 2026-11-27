from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb

URL_COBROS = "https://payments.example.com/api/v1/charges"


def test_pago_rechazado_no_registra_pedido_ni_descuenta_stock(requests_mock):
    """Integración bottom-up: PaymentGateway real + OrderService real.

    Se empieza desde la capa inferior (PaymentGateway), ejecutando su
    código real contra una respuesta HTTP simulada con requests_mock.
    Sobre ella se incorpora OrderService, la capa de negocio real que la
    usa. La base de datos se sustituye con FakeDb porque todavía no está
    desplegada.
    """
    # Preparación: la pasarela responderá 402 (pago rechazado).
    requests_mock.post(
        URL_COBROS,
        status_code=402,
        json={"reason": "insufficient_funds"},
    )
    db = FakeDb(stock={"CUADERNO": 5}, prices={"CUADERNO": 10.0})
    servicio = OrderService(db, PaymentGateway())

    # Ejecución
    resultado = servicio.place_order("CUADERNO", 1, "tok_rechazado")

    # Comprobaciones: con el pago rechazado, el pedido no debe registrarse
    # y el stock debe permanecer intacto.
    assert requests_mock.last_request.json() == {
        "card_token": "tok_rechazado",
        "amount": 11.6,
    }
    assert resultado["status"] != "CONFIRMED"
    assert db.orders == {}
    assert db.get_stock("CUADERNO") == 5
