
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = str(Path("/Users/user/Documents/CS5351/Project/PaperTrace-D-answer-panel-67/src/papertrace/answer/preview.py"))
KEY = "papertrace-answer-panel-preview"

def state(at):
    return at.session_state[KEY]

at = AppTest.from_file(APP, default_timeout=60)
at.run()
st0 = state(at)
print("first load: calls=", st0.generation_port.calls, "projection_reads=", st0.projection_port.reads)
print("first load info:", [i.value for i in at.info])
assert st0.generation_port.calls == 0
btn = at.button[0]
print("button label:", btn.label)
btn.click().run()
st1 = state(at)
v = st1.panel._view
print("after Generate: calls=", st1.generation_port.calls)
print("release:", v.release_decision.status, v.release_decision.reason_codes)
print("citations:", v.citation_evidence_ids)
print("texts:", [t.value for t in at.text])
assert st1.generation_port.calls == 1
at.run()
st2 = state(at)
print("after plain rerun: calls=", st2.generation_port.calls)
assert st2.generation_port.calls == 1
print("subheaders:", [h.value for h in at.subheader])
print("OK")
