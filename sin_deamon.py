# Necesitarás instalar Flask: pip install Flask
from flask import Flask, request, jsonify
import requests  # Necesitarás instalar requests: pip install requests
# En sin_daemon.py
from adapters.filesystem import FilesystemAdapter
from adapters.process import ProcessAdapter
from adapters.service import ServiceAdapter

app = Flask(__name__)

# --- Configuración (en un sistema real, esto estaría en un archivo de config) ---
HOST_IP = "127.0.0.1"  # La IP de esta máquina
DAEMON_PORT = 5000
PEERS = {
    # Aquí irían los otros daemons de la red
    # "maquina-prod": "http://192.168.1.200:5000"
}

# --- Instanciamos los adaptadores ---
fs_adapter = FilesystemAdapter()
proc_adapter = ProcessAdapter()
service_adapter = ServiceAdapter()

# --- Motor de Resolución ---


@app.route("/resolve")
def resolve_name():
    path = request.args.get("path")
    if not path:
        return jsonify({"error": "Path parameter is required"}), 400

    parts = path.strip("/").split("/")

    # --- Lógica para recursos de HOSTS ---
    if parts[0] == "hosts":
        hostname = parts[1]
        adapter_type = parts[2]
        resource_path = "/" + "/".join(parts[3:])

        # Si el recurso es para otra máquina, reenviamos la petición
        if hostname in PEERS:
            try:
                peer_url = PEERS[hostname]
                response = requests.get(
                    f"{peer_url}/resolve", params={"path": path})
                return jsonify(response.json()), response.status_code
            except requests.RequestException as e:
                return jsonify({"error": f"Could not contact peer '{hostname}': {e}"}), 503

        # Si el recurso es para esta máquina (o no se especifica un peer conocido)
        if adapter_type == "fs":
            result, code = fs_adapter.get_info(resource_path)
            return jsonify(result), code
        elif adapter_type == "procs":
            result, code = proc_adapter.get_info(resource_path)
            return jsonify(result), code

    # --- Lógica para recursos de SERVICIOS ---
    elif parts[0] == "services":
        result, code = service_adapter.get_info(path)
        return jsonify(result), code

    return jsonify({"error": "Invalid namespace, must start with /hosts/ or /services/"}), 400


if __name__ == "__main__":
    print(f"🚀 SIN Daemon running on http://{HOST_IP}:{DAEMON_PORT}")
    app.run(host=HOST_IP, port=DAEMON_PORT)
