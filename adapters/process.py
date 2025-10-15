import psutil
import json

class ProcessAdapter:
    def __init__(self):
        pass
    
    def get_info(self, path):
        """Get information about processes"""
        try:
            # Parse the path to get process info requested
            # Expected format: /pid/123 or /name/process_name or just / for all processes
            path = path.strip('/')
            
            if not path:
                # Return list of all processes
                processes = []
                for proc in psutil.process_iter(['pid', 'name', 'status', 'cpu_percent', 'memory_percent']):
                    try:
                        processes.append(proc.info)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
                return {"processes": processes}, 200
            
            parts = path.split('/')
            if len(parts) >= 2:
                identifier_type = parts[0]
                identifier_value = parts[1]
                
                if identifier_type == 'pid':
                    try:
                        pid = int(identifier_value)
                        proc = psutil.Process(pid)
                        info = {
                            'pid': proc.pid,
                            'name': proc.name(),
                            'status': proc.status(),
                            'cpu_percent': proc.cpu_percent(),
                            'memory_percent': proc.memory_percent(),
                            'create_time': proc.create_time(),
                            'cmdline': proc.cmdline()
                        }
                        return info, 200
                    except (ValueError, psutil.NoSuchProcess):
                        return {"error": f"Process with PID {identifier_value} not found"}, 404
                    except psutil.AccessDenied:
                        return {"error": f"Access denied to process {identifier_value}"}, 403
                
                elif identifier_type == 'name':
                    processes = []
                    for proc in psutil.process_iter(['pid', 'name', 'status', 'cpu_percent', 'memory_percent']):
                        try:
                            if proc.info['name'].lower() == identifier_value.lower():
                                processes.append(proc.info)
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            continue
                    
                    if processes:
                        return {"processes": processes}, 200
                    else:
                        return {"error": f"No processes found with name '{identifier_value}'"}, 404
            
            return {"error": "Invalid process path format. Use /pid/123 or /name/process_name"}, 400
            
        except Exception as e:
            return {"error": f"Error getting process info: {str(e)}"}, 500