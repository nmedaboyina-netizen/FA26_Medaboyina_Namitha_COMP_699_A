import io
import json
from src.models.evidence_event import validate_event
from src.algorithms.alternative_timelines import generate_alternatives


def test_release_validation():
    base = dict(description='A', location='Lab', start_time='2026-01-10T09:00', end_time='2026-01-10T09:00', duration_minutes=0)
    assert not validate_event(base)[1]
    for changes in ({'start_time':''}, {'duration_minutes':'nan'}, {'description':123}):
        assert validate_event({**base, **changes})[1]


def test_release_chronological_orders():
    events = [{'event_id':1,'start_time':'2026-01-10T09:00'}, {'event_id':2,'start_time':'2026-01-10T09:10'}]
    assert generate_alternatives(events, []) == [[1,2]]


def test_release_zero_duration_import(client):
    data = [dict(description='Point',location='Lab',start_time='2026-01-10T09:00',end_time='2026-01-10T09:00',duration_minutes=0)]
    client.post('/data/import',data={'file':(io.BytesIO(json.dumps(data).encode()),'point.json')})
    assert json.loads(client.get('/data/export/json').data)[0]['duration_minutes'] == 0


def test_release_conflicting_demo_and_snapshot(client):
    client.post('/demo/load',data={'scenario':'conflicting'})
    result=client.post('/analysis/run')
    url=result.headers['Location']
    before=json.loads(client.get(url+'/export').data)
    assert before['status']=='INCONSISTENT'
    client.post('/events/1/delete')
    after=json.loads(client.get(url+'/export').data)
    assert before==after
    assert client.get(url+'/export/csv').status_code==200
