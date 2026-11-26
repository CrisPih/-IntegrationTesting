from app import cli
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_cli_y_servicio_confirman_pedido_con_iva(mocker, capsys):
    """Integración top-down: CLI real + OrderService real.

    Se empieza desde la capa superior (CLI) y se incorpora el componente
    real de la capa siguiente (OrderService). Las capas inferiores, que no
    están desplegadas, se sustituyen: la base de datos con FakeDb y la
    pasarela de pagos con un mock que aprueba el cobro.
    """
    # Preparación
    db = FakeDb(stock={"TAZA": 9}, prices={"TAZA": 7.5})
    pasarela = mocker.Mock(spec=PaymentGateway)
    pasarela.charge.return_value = {"approved": True, "transaction_id": "tx_1"}
    servicio = OrderService(db, pasarela)
    mocker.patch("app.cli.build_service", return_value=servicio)
    mocker.patch("builtins.input", side_effect=["TAZA", "2", "tok_ok"])

    # Ejecución
    codigo = cli.main()

    # Comprobaciones
    assert codigo == 0
    assert capsys.readouterr().out == "OK: pedido ORD-1 confirmado, total=17.4\n"
    pasarela.charge.assert_called_once_with("tok_ok", 17.4)
    assert db.orders["ORD-1"] == {
        "product_id": "TAZA",
        "quantity": 2,
        "total": 17.4,
        "transaction_id": "tx_1",
    }
