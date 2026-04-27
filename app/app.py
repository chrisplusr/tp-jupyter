import io
import threading
import traceback
from contextlib import redirect_stdout, redirect_stderr
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)
# Namespace persistente entre células (como Jupyter)
_namespace = {}
_namespace_lock = threading.Lock()

EXECUTION_TIMEOUT = 30 


def _run_code(code, result_container):
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    try:
        with redirect_stdout(stdout_buf), redirect_stderr(stderr_buf):
            with _namespace_lock:
                exec(code, _namespace)
        out = stdout_buf.getvalue()
        err = stderr_buf.getvalue()
        result_container["output"] = out + (("\n" + err) if err else "")
        result_container["error"] = False
    except Exception:
        result_container["output"] = traceback.format_exc()
        result_container["error"] = True


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/execute", methods=["POST"])
def execute():
    code = request.json.get("code", "").strip()
    if not code:
        return jsonify({"output": "", "error": False})

    result = {}
    thread = threading.Thread(target=_run_code, args=(code, result), daemon=True)
    thread.start()
    thread.join(timeout=EXECUTION_TIMEOUT)

    if thread.is_alive():
        _namespace.clear()
        return jsonify({
            "output": f"TimeoutError: execução excedeu {EXECUTION_TIMEOUT}s. Namespace resetado.",
            "error": True,
        })

    return jsonify(result)


@app.route("/reset", methods=["POST"])
def reset():
    _namespace.clear()
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=6543)
