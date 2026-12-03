import benchmark_api as api
from benchmarks import stress, summarize, export_csv
from search import Limits
from pathlib import Path

def test_persistence(tmp_path,monkeypatch):
    monkeypatch.setattr(api,"DB",tmp_path/"history.sqlite3")
    assert api.restore()=={}
    job=dict(id="test",status="completed",rows=[{"algorithm":"bfs","verified":True}],summary=[],total=1)
    api.persist(job)
    assert api.restore()["test"]==job
    job["status"]="running"
    api.persist(job)
    recovered=api.restore()["test"]
    assert recovered["status"]=="failed" and recovered["rows"]==job["rows"]
    assert api.restore()["test"]==recovered

def test_hundred_trial_stress():
    rows=list(stress([1],100,42,["bidirectional"],Limits(seconds=5,depth=2)))
    assert len(rows)==100
    assert all(r["verified"] and r["peak_rss_mb"]>0 for r in rows)
    assert len({r["seed"] for r in rows})==100
    assert summarize(rows)[0]["success_rate"]==1
    assert len(export_csv(rows).splitlines())==101
