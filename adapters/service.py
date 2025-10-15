import subprocess
import json

class ServiceAdapter:
    def __init__(self):
        pass
    
    def get_info(self, path):
        """Get information about Windows services"""
        try:
            # Parse the path to get service info requested
            # Expected format: /services/service_name or /services for all services
            path = path.strip('/')
            
            if path == 'services' or not path:
                # Return list of all services
                try:
                    result = subprocess.run(
                        ['powershell', '-Command', 'Get-Service | Select-Object Name, Status, StartType | ConvertTo-Json'],
                        capture_output=True,
                        text=True,
                        timeout=30
                    )
                    
                    if result.returncode == 0:
                        services = json.loads(result.stdout)
                        return {"services": services}, 200
                    else:
                        return {"error": f"Failed to get services list: {result.stderr}"}, 500
                        
                except subprocess.TimeoutExpired:
                    return {"error": "Timeout getting services list"}, 500
                except json.JSONDecodeError:
                    return {"error": "Failed to parse services data"}, 500
            
            # Extract service name from path
            parts = path.split('/')
            if len(parts) >= 2 and parts[0] == 'services':
                service_name = parts[1]
                
                try:
                    # Get specific service info
                    result = subprocess.run(
                        ['powershell', '-Command', f'Get-Service -Name "{service_name}" -ErrorAction Stop | Select-Object Name, Status, StartType, DisplayName | ConvertTo-Json'],
                        capture_output=True,
                        text=True,
                        timeout=15
                    )
                    
                    if result.returncode == 0:
                        service_info = json.loads(result.stdout)
                        return service_info, 200
                    else:
                        return {"error": f"Service '{service_name}' not found"}, 404
                        
                except subprocess.TimeoutExpired:
                    return {"error": f"Timeout getting info for service '{service_name}'"}, 500
                except json.JSONDecodeError:
                    return {"error": "Failed to parse service data"}, 500
            
            return {"error": "Invalid service path format. Use /services/service_name"}, 400
            
        except Exception as e:
            return {"error": f"Error getting service info: {str(e)}"}, 500