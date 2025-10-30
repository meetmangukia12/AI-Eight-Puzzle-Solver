from flask import Flask, render_template, request, jsonify
from solver import astar, parse_state, is_solvable, random_solvable_state, GOAL

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")



@app.route("/api/solve", methods=["POST"])
def api_solve():

    data = request.get_json(force=True)
    start_raw = data.get("start", "").strip()
    heuristic = data.get("heuristic", "manhattan")
    try:
        start = parse_state(start_raw)
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400

    result = astar(start, heuristic=heuristic)
    return jsonify({"ok": True, "result": result})

@app.route("/api/check", methods=["POST"])
def api_check():
    data = request.get_json(force=True)

    start_raw = data.get("start", "").strip()
    try:
        s = parse_state(start_raw)
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    return jsonify({"ok": True, "solvable": is_solvable(s)})

@app.route("/api/random", methods=["GET"])
def api_random():
    s = random_solvable_state()
    return jsonify({"ok": True, "state": list(s)})

@app.route("/api/goal", methods=["GET"])
def api_goal():
    return jsonify({"ok": True, "state": list(GOAL)})



if __name__ == "__main__":
    app.run(debug=True)
