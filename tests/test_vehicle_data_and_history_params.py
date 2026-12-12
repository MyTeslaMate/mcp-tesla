"""Query parameters for vehicle_data (endpoints) and charging history (pageNo)."""

from __future__ import annotations

from tesla_mcp.modules.charging import ChargingModule
from tesla_mcp.modules.vehicles import VehicleEndpoints

VIN = "5YJ3E1EA0KF000000"


class RecordingClient:
    def __init__(self):
        self.calls = []

    def get(self, endpoint, *, context, params=None):
        self.calls.append((endpoint, params))
        return {"response": {}}


def test_vehicle_data_default_sends_no_endpoints():
    m = VehicleEndpoints(RecordingClient())
    m.get_vehicle_data(VIN, bearer_token="t")
    assert m.client.calls == [(f"/api/1/vehicles/{VIN}/vehicle_data", None)]


def test_vehicle_data_endpoints_for_schedules():
    m = VehicleEndpoints(RecordingClient())
    m.get_vehicle_data(VIN, bearer_token="t", endpoints="charge_schedule_data;preconditioning_schedule_data")
    assert m.client.calls == [
        (f"/api/1/vehicles/{VIN}/vehicle_data", {"endpoints": "charge_schedule_data;preconditioning_schedule_data"})
    ]


def test_vehicle_data_endpoints_accepts_commas_and_spaces():
    m = VehicleEndpoints(RecordingClient())
    m.get_vehicle_data(VIN, bearer_token="t", endpoints=" charge_schedule_data, preconditioning_schedule_data ;")
    assert m.client.calls[0][1] == {"endpoints": "charge_schedule_data;preconditioning_schedule_data"}


def test_charging_history_sends_page_as_pageNo():
    m = ChargingModule(RecordingClient())
    m.charging_history(bearer_token="t", vin=VIN, page=2, page_size=5)
    _, params = m.client.calls[0]
    assert params == {"vin": VIN, "pageNo": 2, "pageSize": 5}
