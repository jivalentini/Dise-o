def test_sin_criterios(cliente, consultor):
    r = cliente.get("/api/orden-merito/puestos", headers=consultor)
    assert r.status_code == 400


def test_6A_puesto_sin_evaluaciones(cliente, consultor):
    pm01 = cliente.get("/api/orden-merito/puestos", params={"codigo": "PM-01"}, headers=consultor).json()[0]
    r = cliente.get(f"/api/orden-merito/puestos/{pm01['id']}/evaluaciones", headers=consultor)
    assert r.status_code == 409 and r.json()["mensaje"] == "El puesto seleccionado no posee evaluaciones."


def test_orden_de_merito_todas(cliente, consultor):
    puesto = cliente.get("/api/orden-merito/puestos", params={"codigo": "DEV-BE"}, headers=consultor).json()[0]
    assert puesto["cantidad_candidatos"] == 9 and puesto["cantidad_evaluaciones_completas"] == 6
    evals = cliente.get(f"/api/orden-merito/puestos/{puesto['id']}/evaluaciones", headers=consultor).json()
    assert len(evals) == 2
    om = cliente.post("/api/orden-merito", json={"puesto_id": puesto["id"], "todas": True}, headers=consultor).json()

    completos = om["orden_merito"] + om["no_superan_minimos"]
    assert len(completos) == 6
    puntajes = [i["puntaje_total"] for i in om["orden_merito"]]
    assert puntajes == sorted(puntajes, reverse=True)
    assert all(i["supera_minimos"] for i in om["orden_merito"])
    assert all(i["supera_minimos"] is False for i in om["no_superan_minimos"])
    assert all(i["fecha_fin"] and i["ultimo_ingreso"] is None for i in completos)

    otros = {g["estado"]: g["candidatos"] for g in om["otros_estados"]}
    assert set(otros) >= {"Incompleto", "Sin Contestar"}
    for grupo in otros.values():
        assert all(i["puntaje_total"] is None for i in grupo)  # Obs. (1)


def test_orden_de_merito_una_evaluacion(cliente, consultor):
    puesto = cliente.get("/api/orden-merito/puestos", params={"codigo": "DEV-BE"}, headers=consultor).json()[0]
    evals = cliente.get(f"/api/orden-merito/puestos/{puesto['id']}/evaluaciones", headers=consultor).json()
    om = cliente.post("/api/orden-merito", json={"puesto_id": puesto["id"], "evaluacion_ids": [evals[1]["id"]]}, headers=consultor).json()
    assert len(om["orden_merito"] + om["no_superan_minimos"]) == 2 and om["otros_estados"] == []
