from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb

URL_COBROS = "https://payments.example.com/api/v1/charges"


def test_pedido_aprobado_guarda_transaccion_y_descuenta_stock(requests_mock):
    requests_mock.post(URL_COBROS, status_code=200, json={"transaction_id": "tx_123"})
    db = FakeDb(stock={"TAZA": 9}, prices={"TAZA": 7.5})
    servicio = OrderService(db, PaymentGateway())

    resultado = servicio.place_order("TAZA", 2, "tok_visa")

    assert requests_mock.last_request.json()["amount"] == 17.4
    assert db.orders[resultado["order_id"]]["transaction_id"] == "tx_123"
    assert db.get_stock("TAZA") == 7