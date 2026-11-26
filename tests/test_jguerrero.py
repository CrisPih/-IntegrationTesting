from app import cli
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_cli_rechaza_pedido_sin_stock_y_no_cobra(mocker, capsys):
    """Integración top-down: CLI real + OrderService real.

    Se empieza desde la capa superior (CLI) y se incorpora el componente
    real de la capa siguiente (OrderService). Las capas inferiores, que no
    están desplegadas, se sustituyen: la base de datos con FakeDb y la
    pasarela de pagos con un mock para verificar que nunca se cobre.
    """
    # Preparación
    db = FakeDb(stock={"TAZA": 1}, prices={"TAZA": 7.5})
    pasarela = mocker.Mock(spec=PaymentGateway)
    servicio = OrderService(db, pasarela)
    mocker.patch("app.cli.build_service", return_value=servicio)
    mocker.patch("builtins.input", side_effect=["TAZA", "5", "tok_ok"])

    # Ejecución
    codigo = cli.main()

    # Comprobaciones
    assert codigo == 1
    assert capsys.readouterr().out == (
        "ERROR: sin stock (Stock insuficiente para 'TAZA': "
        "solicitado=5, disponible=1.)\n"
    )
    pasarela.charge.assert_not_called()
    assert db.orders == {}
    assert db.get_stock("TAZA") == 1
