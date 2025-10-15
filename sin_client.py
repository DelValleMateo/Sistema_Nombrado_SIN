import json
import psutil
import os
print("--- INICIANDO CLIENTE, ESTE MENSAJE DEBE APARECER SIEMPRE ---")


# --- Adaptador Base (para mantener un diseño limpio) ---


class BaseAdapter:
    def get_info(self, resource_path):
        raise NotImplementedError(
            "Cada adaptador debe implementar este método.")

# --- Adaptador para el Sistema de Archivos ---


class FilesystemAdapter(BaseAdapter):
    """Sabe cómo interactuar con archivos y directorios locales."""

    def get_info(self, file_path):
        try:
            if not os.path.exists(file_path):
                return {"error": "File or directory not found"}, 404

            if os.path.isdir(file_path):
                return {
                    "type": "directory",
                    "path": file_path,
                    "contents": os.listdir(file_path)
                }
            else:  # Es un archivo
                return {
                    "type": "file",
                    "path": file_path,
                    "size_bytes": os.path.getsize(file_path)
                }
        except Exception as e:
            return {"error": str(e)}, 500

# --- Adaptador para los Procesos ---


class ProcessAdapter(BaseAdapter):
    """Sabe cómo obtener información sobre procesos en ejecución."""

    def get_info(self, pid_str):
        try:
            # El path será algo como "/1234", necesitamos limpiar el "/" y convertirlo a entero
            pid = int(pid_str.strip("/"))
            p = psutil.Process(pid)
            return {
                "type": "process",
                "pid": pid,
                "name": p.name(),
                "status": p.status(),
                "cpu_percent": p.cpu_percent(interval=0.1),
                "memory_mb": p.memory_info().rss / (1024 * 1024)
            }
        except (ValueError, psutil.NoSuchProcess):
            return {"error": f"Process with PID {pid_str} not found"}, 404
        except Exception as e:
            return {"error": str(e)}, 500

# --- Adaptador para Servicios (Simulado) ---


class ServiceAdapter(BaseAdapter):
    """
    Simula un registro de servicios. En un sistema real,
    esto consultaría a Consul, Zookeeper, etcd, etc.
    """

    def __init__(self):
        self._services = {
            "/database/primary": {"type": "service", "name": "database-primary", "address": "192.168.1.100:5432"},
            "/web/instance-01": {"type": "service", "name": "web-instance-01", "address": "192.168.1.101:80"}
        }

    def get_info(self, service_path):
        # El path completo es el identificador, ej: "/services/database/primary"
        # quitamos 'services'
        service_name = "/".join(service_path.strip("/").split("/")[1:])
        service_key = "/" + service_name

        if service_key in self._services:
            return self._services[service_key]
        return {"error": f"Service '{service_name}' not found"}, 404
