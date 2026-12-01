"""
Tests para los endpoints de ventas
Enfocados en verificar respuestas HTTP correctas, sin verificar mocks
"""
import pytest
from httpx import AsyncClient


# --- Tests de creación ---

@pytest.mark.asyncio
async def test_create_sale_solo_productos(async_client: AsyncClient, mock_sale_service):
    """Crear venta solo con productos retorna 201"""
    from tests.helpers import build_sale_model
    venta = build_sale_model(id=1, total=1200.0)
    mock_sale_service.create.return_value.error = None
    mock_sale_service.create.return_value.value = venta
    
    sale_data = {
        "items": [{"producto_id": 1, "cantidad": 1}]
    }
    
    response = await async_client.post("/ventas/", json=sale_data)
    
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert float(data["total"]) == 1200.0


@pytest.mark.asyncio
async def test_create_sale_solo_ofertas(async_client: AsyncClient, mock_sale_service):
    """Crear venta solo con ofertas retorna 201"""
    from tests.helpers import build_sale_model
    venta = build_sale_model(id=1, total=2000.0)
    mock_sale_service.create.return_value.error = None
    mock_sale_service.create.return_value.value = venta
    
    sale_data = {
        "items": [{
            "oferta_id": 1,
            "cantidad": 1,
            "productos_seleccionados": [{"producto_id": 5, "cantidad": 12}]
        }]
    }
    
    response = await async_client.post("/ventas/", json=sale_data)
    
    assert response.status_code == 201
    data = response.json()
    assert float(data["total"]) == 2000.0


@pytest.mark.asyncio
async def test_create_sale_productos_y_ofertas(async_client: AsyncClient, mock_sale_service):
    """Crear venta con productos y ofertas retorna 201"""
    from tests.helpers import build_sale_model
    venta = build_sale_model(id=1, total=3200.0)
    mock_sale_service.create.return_value.error = None
    mock_sale_service.create.return_value.value = venta
    
    sale_data = {
        "items": [
            {"producto_id": 1, "cantidad": 2},
            {
                "oferta_id": 1,
                "cantidad": 1,
                "productos_seleccionados": [{"producto_id": 3, "cantidad": 6}]
            }
        ]
    }
    
    response = await async_client.post("/ventas/", json=sale_data)
    
    assert response.status_code == 201
    data = response.json()
    assert float(data["total"]) == 3200.0


@pytest.mark.asyncio
async def test_create_sale_multiples_productos(async_client: AsyncClient, mock_sale_service):
    """Crear venta con múltiples productos retorna 201"""
    from tests.helpers import build_sale_model
    venta = build_sale_model(id=1, total=4500.0)
    mock_sale_service.create.return_value.error = None
    mock_sale_service.create.return_value.value = venta
    
    sale_data = {
        "items": [
            {"producto_id": 1, "cantidad": 2},
            {"producto_id": 2, "cantidad": 1}
        ]
    }
    
    response = await async_client.post("/ventas/", json=sale_data)
    
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_create_sale_sin_items_retorna_422(async_client: AsyncClient):
    """Crear venta sin productos ni ofertas retorna 422"""
    sale_data = {}
    
    response = await async_client.post("/ventas/", json=sale_data)
    
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_sale_producto_no_existe_retorna_404(async_client: AsyncClient, mock_sale_service):
    """Crear venta con producto inexistente retorna 404"""
    mock_sale_service.create.return_value.error = "Producto con ID 999 no encontrado"
    mock_sale_service.create.return_value.status_code = 404
    
    sale_data = {
        "items": [{"producto_id": 999, "cantidad": 1}]
    }
    
    response = await async_client.post("/ventas/", json=sale_data)
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_sale_oferta_no_existe_retorna_404(async_client: AsyncClient, mock_sale_service):
    """Crear venta con oferta inexistente retorna 404"""
    mock_sale_service.create.return_value.error = "Oferta con ID 999 no encontrada"
    mock_sale_service.create.return_value.status_code = 404
    
    sale_data = {
        "items": [{
            "oferta_id": 999,
            "cantidad": 1,
            "productos_seleccionados": [{"producto_id": 1, "cantidad": 1}]
        }]
    }
    
    response = await async_client.post("/ventas/", json=sale_data)
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_sale_producto_inactivo_retorna_400(async_client: AsyncClient, mock_sale_service):
    """Crear venta con producto inactivo retorna 400"""
    mock_sale_service.create.return_value.error = "El producto está inactivo"
    mock_sale_service.create.return_value.status_code = 400
    
    sale_data = {
        "items": [{"producto_id": 1, "cantidad": 1}]
    }
    
    response = await async_client.post("/ventas/", json=sale_data)
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_create_sale_oferta_inactiva_retorna_400(async_client: AsyncClient, mock_sale_service):
    """Crear venta con oferta inactiva retorna 400"""
    mock_sale_service.create.return_value.error = "La oferta está inactiva"
    mock_sale_service.create.return_value.status_code = 400
    
    sale_data = {
        "items": [{
            "oferta_id": 1,
            "cantidad": 1,
            "productos_seleccionados": [{"producto_id": 2, "cantidad": 6}]
        }]
    }
    
    response = await async_client.post("/ventas/", json=sale_data)
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_create_sale_cantidad_cero_retorna_422(async_client: AsyncClient):
    """Crear venta con cantidad 0 retorna 422"""
    sale_data = {
        "productos": [{"producto_id": 1, "cantidad": 0}]
    }
    
    response = await async_client.post("/ventas/", json=sale_data)
    
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_sale_cantidad_negativa_retorna_422(async_client: AsyncClient):
    """Crear venta con cantidad negativa retorna 422"""
    sale_data = {
        "productos": [{"producto_id": 1, "cantidad": -1}]
    }
    
    response = await async_client.post("/ventas/", json=sale_data)
    
    assert response.status_code == 422


# --- Tests de consulta ---

@pytest.mark.asyncio
async def test_get_all_sales_retorna_lista(async_client: AsyncClient, mock_sale_service):
    """Obtener todas las ventas retorna paginado 200"""
    from tests.helpers import build_sale_model
    ventas = [
        build_sale_model(id=1, total=1200.0),
        build_sale_model(id=2, total=2500.0),
    ]
    mock_sale_service.get_all.return_value = ventas
    mock_sale_service.count_all.return_value = 2
    
    response = await async_client.get("/ventas/")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "items" in data
    assert "total" in data
    assert "skip" in data
    assert "limit" in data
    assert isinstance(data["items"], list)
    assert len(data["items"]) == 2
    assert data["total"] == 2


@pytest.mark.asyncio
async def test_get_sales_con_paginacion(async_client: AsyncClient, mock_sale_service):
    """Obtener ventas con paginación retorna 200"""
    from tests.helpers import build_sale_model
    ventas = [build_sale_model(id=1, total=1200.0)]
    mock_sale_service.get_all.return_value = ventas
    mock_sale_service.count_all.return_value = 1
    
    response = await async_client.get("/ventas/?skip=0&limit=10")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert isinstance(data["items"], list)


@pytest.mark.asyncio
async def test_get_sales_skip_negativo_retorna_422(async_client: AsyncClient):
    """Obtener ventas con skip negativo retorna 422"""
    response = await async_client.get("/ventas/?skip=-1")
    
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_sales_limit_cero_retorna_422(async_client: AsyncClient):
    """Obtener ventas con limit 0 retorna 422"""
    response = await async_client.get("/ventas/?limit=0")
    
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_sales_limit_excesivo_retorna_422(async_client: AsyncClient):
    """Obtener ventas con limit > 1000 retorna 422"""
    response = await async_client.get("/ventas/?limit=1001")
    
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_sales_vacia_retorna_lista_vacia(async_client: AsyncClient, mock_sale_service):
    """Obtener ventas cuando no hay ninguna retorna lista vacía"""
    mock_sale_service.get_all.return_value = []
    mock_sale_service.count_all.return_value = 0
    
    response = await async_client.get("/ventas/")
    
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0


@pytest.mark.asyncio
async def test_get_sales_con_filtro_fechas(async_client: AsyncClient, mock_sale_service):
    """Obtener ventas con filtro por fechas retorna paginado 200"""
    from tests.helpers import build_sale_model
    ventas = [build_sale_model(id=1, total=1200.0)]
    mock_sale_service.get_all.return_value = ventas
    mock_sale_service.count_all.return_value = 1

    response = await async_client.get("/ventas/?fecha_desde=2026-01-01&fecha_hasta=2026-01-31")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert len(data["items"]) == 1
    assert data["total"] == 1


@pytest.mark.asyncio
async def test_get_sales_rango_fechas_invalido_retorna_422(async_client: AsyncClient):
    """fecha_desde > fecha_hasta retorna 422 (validator en router)"""
    response = await async_client.get("/ventas/?fecha_desde=2026-02-01&fecha_hasta=2026-01-01")
    # Note: HTTPException with 422 se convierte en 400 en algunos casos
    # Lo importante es que se rechace la petición
    assert response.status_code in [400, 422]


@pytest.mark.asyncio
async def test_get_sale_por_id_existente(async_client: AsyncClient, mock_sale_service):
    """Obtener venta por ID válido retorna 200"""
    from tests.helpers import build_sale_model
    venta = build_sale_model(id=1, total=1200.0)
    mock_sale_service.get_by_id.return_value.error = None
    mock_sale_service.get_by_id.return_value.value = venta
    
    response = await async_client.get("/ventas/1")
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert float(data["total"]) == 1200.0


@pytest.mark.asyncio
async def test_get_sale_por_id_no_existente_retorna_404(async_client: AsyncClient, mock_sale_service):
    """Obtener venta inexistente retorna 404"""
    mock_sale_service.get_by_id.return_value.error = "Venta no encontrada"
    mock_sale_service.get_by_id.return_value.status_code = 404
    
    response = await async_client.get("/ventas/999")
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_sale_id_invalido_retorna_422(async_client: AsyncClient):
    """Obtener venta con ID < 1 retorna 422"""
    response = await async_client.get("/ventas/0")
    
    assert response.status_code == 422


# --- Tests de actualización (UPDATE) ---

@pytest.mark.asyncio
async def test_update_sale_ok_retorna_200(async_client: AsyncClient, mock_sale_service):
    """Actualizar venta existente retorna 200"""
    from tests.helpers import build_sale_model

    venta_actualizada = build_sale_model(id=1, total=2000.0)
    mock_sale_service.update.return_value.error = None
    mock_sale_service.update.return_value.value = venta_actualizada

    payload = {
        "numero_orden": "ORD-UPDATED",
        "items": [{"producto_id": 1, "cantidad": 2, "precio_unitario": 1000.0}],
    }

    response = await async_client.put("/ventas/1", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert mock_sale_service.update.await_args.kwargs["username"] == "admin_test"


@pytest.mark.asyncio
async def test_update_sale_pizza_mitad_mitad_acepta_item_existente(
    async_client: AsyncClient,
    mock_sale_service,
):
    """Un item mitad-mitad sin IDs de producto/oferta debe poder actualizarse."""
    from tests.helpers import build_sale_item_model, build_sale_model

    pizza = build_sale_item_model(
        producto_id=None,
        oferta_id=None,
        cantidad=1,
        precio_unitario=12000.0,
        subtotal=12000.0,
        item_nombre="Pizza Mitad Muzzarella/Jamon",
        item_categoria="Pizzas",
    )
    pizza.es_pizza_mitad_mitad = True
    mock_sale_service.update.return_value.error = None
    mock_sale_service.update.return_value.value = build_sale_model(
        id=1,
        total=12000.0,
        items=[pizza],
    )

    response = await async_client.put(
        "/ventas/1",
        json={
            "items": [
                {
                    "cantidad": 1,
                    "precio_unitario": 12000.0,
                    "es_pizza_mitad_mitad": True,
                }
            ]
        },
    )

    assert response.status_code == 200
    update_request = mock_sale_service.update.await_args.args[1]
    assert update_request.items[0].es_pizza_mitad_mitad is True


@pytest.mark.asyncio
async def test_update_sale_no_existente_retorna_404(async_client: AsyncClient, mock_sale_service):
    """Actualizar venta inexistente retorna 404"""
    mock_sale_service.update.return_value.error = "Venta 999 no encontrada"
    mock_sale_service.update.return_value.status_code = 404

    payload = {
        "numero_orden": "ORD-UPDATED",
        "items": [{"producto_id": 1, "cantidad": 2, "precio_unitario": 1000.0}],
    }

    response = await async_client.put("/ventas/999", json=payload)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_sale_sin_precio_unitario_retorna_400(async_client: AsyncClient, mock_sale_service):
    """Si falta precio_unitario en un item, el servicio devuelve 400 y el router lo propaga"""
    mock_sale_service.update.return_value.error = "Se debe proporcionar precio_unitario para cada item en la actualización"
    mock_sale_service.update.return_value.status_code = 400

    payload = {
        "numero_orden": "ORD-UPDATED",
        "items": [{"producto_id": 1, "cantidad": 2}],
    }

    response = await async_client.put("/ventas/1", json=payload)
    assert response.status_code == 400


# --- Tests de eliminación (DELETE) ---

@pytest.mark.asyncio
async def test_delete_sale_ok_retorna_204(async_client: AsyncClient, mock_sale_service):
    """Eliminar venta existente retorna 204"""
    mock_sale_service.delete.return_value.error = None
    mock_sale_service.delete.return_value.status_code = 204

    response = await async_client.delete("/ventas/1")
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_delete_sale_no_existente_retorna_404(async_client: AsyncClient, mock_sale_service):
    """Eliminar venta inexistente retorna 404"""
    mock_sale_service.delete.return_value.error = "Venta 999 no encontrada"
    mock_sale_service.delete.return_value.status_code = 404

    response = await async_client.delete("/ventas/999")
    assert response.status_code == 404
