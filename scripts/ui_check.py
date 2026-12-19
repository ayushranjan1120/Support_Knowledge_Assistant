from streamlit.testing.v1 import AppTest
import sys
at = AppTest.from_file(str(__import__("pathlib").Path(__file__).resolve().parents[1]/"app"/"streamlit_app.py"), default_timeout=120)
at.query_params["q"] = sys.argv[1]; at.query_params["role"] = sys.argv[2]; at.query_params["run"] = "1"
at.run()
print("exceptions:", [e.value for e in at.exception])
print("metrics:", [(m.label, m.value) for m in at.metric])
print("warnings:", [w.value for w in at.warning], "errors:", [e.value for e in at.error], "info:", [i.value for i in at.info])
print("md:", [m.value[:120] for m in at.markdown][:8])
