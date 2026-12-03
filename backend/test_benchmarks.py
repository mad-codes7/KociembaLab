import csv
import io
from fastapi.testclient import TestClient
from main import app
from cube import SOLVED, sequence
from search import Limits
from benchmarks import compare, stress, summarize, export_csv

def test_measured_comparison():
    state=sequence(SOLVED,["R","U"])
    rows=compare(state,["bfs","ida_star","kociemba"],Limits(seconds=10,depth=10))
    assert all(r["verified"] and r["peak_rss_mb"]>0 for r in rows)
    assert all(sequence(state,r["moves"])==SOLVED for r in rows)
    assert all(r["engine"]=="C++20" for r in rows)
    assert rows[-1]["nodes_expanded"] is not None

def test_seeded_stress():
    rows=list(stress([1,2],2,42,["bidirectional"],Limits(seconds=5,depth=3)))
    assert len(rows)==4 and all(r["verified"] for r in rows)
    assert len(summarize(rows))==2
    parsed=list(csv.DictReader(io.StringIO(export_csv(rows))))
    assert len(parsed)==4 and parsed[0]["seed"]==str(rows[0]["seed"])

def test_benchmark_api():
    with TestClient(app) as client:
        r=client.post("/api/benchmarks/compare",json={"state":SOLVED,"algorithms":["bfs","iddfs"],"seconds":5})
        assert r.status_code==202
        job=r.json()["id"]
        with client.websocket_connect(f"/api/benchmarks/{job}/stream") as ws:
            while True:
                msg=ws.receive_json()
                if msg["status"] in ("completed","failed","cancelled"): break
        assert msg["status"]=="completed" and msg["completed"]==2
        assert len(client.get(f"/api/benchmarks/{job}").json()["rows"])==2
        result=client.get(f"/api/benchmarks/{job}/csv")
        assert result.status_code==200 and len(list(csv.DictReader(io.StringIO(result.text))))==2
        assert client.post("/api/benchmarks/stress",json={"depths":[-1]}).status_code==422
        assert client.post("/api/benchmarks/compare",json={"state":"bad"}).status_code==422
