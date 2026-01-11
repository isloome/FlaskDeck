import os
import json
import shlex
import subprocess
import logging
from flask import Flask, render_template, jsonify, abort

BASE = os.path.dirname(__file__)
CMD_FILE = os.path.join(BASE, "commands.json")
LOGFILE = os.path.join(BASE, "control.log")

logging.basicConfig(filename=LOGFILE,
                    level=logging.INFO,
                    format='%(asctime)s %(levelname)s %(message)s')

app = Flask(__name__, template_folder=os.path.join(BASE, "templates"), static_folder=os.path.join(BASE, "static"))

def load_commands():
    with open(CMD_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

@app.route('/')
def index():
    try:
        cmds = load_commands()
        return render_template("index.html", commands=cmds)
    except Exception as e:
        app.logger.exception("Failed to load commands or render index")
        return "Server error", 500

@app.route('/run/<cmd_id>', methods=['POST'])
def run_command(cmd_id):
    try:
        cmds = load_commands()
        if cmd_id not in cmds:
            return jsonify({"error": "unknown_command"}), 404
        cmd_entry = cmds[cmd_id]
        cmd = cmd_entry.get("cmd")
        if not cmd:
            return jsonify({"error": "no_cmd_defined"}), 400
        args = shlex.split(cmd)
        app.logger.info("Running command %s -> %s", cmd_id, cmd)
        r = subprocess.run(args, capture_output=True, text=True, check=False)
        app.logger.info("Return %s, out=%s, err=%s", r.returncode, r.stdout, r.stderr)
        return jsonify({"rc": r.returncode, "out": r.stdout, "err": r.stderr})
    except Exception as e:
        app.logger.exception("Exception when running command %s", cmd_id)
        return jsonify({"error": "exception", "detail": str(e)}), 500

if __name__ == "__main__":
    app.run(host="192.168.0.154", port=5000)
