import os
import json
from datetime import datetime

class FilesystemAdapter:
    def __init__(self):
        pass
    
    def get_info(self, path):
        """Get information about a filesystem resource"""
        try:
            # Remove leading slash and convert to Windows path if needed
            if path.startswith('/'):
                path = path[1:]
            
            # Convert forward slashes to backslashes for Windows
            path = path.replace('/', '\\')
            
            if not os.path.exists(path):
                return {"error": f"Path '{path}' not found"}, 404
            
            info = {
                "path": path,
                "exists": True,
                "type": "directory" if os.path.isdir(path) else "file"
            }
            
            # Get file stats
            stat = os.stat(path)
            info.update({
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            })
            
            # If it's a directory, list contents
            if os.path.isdir(path):
                try:
                    info["contents"] = os.listdir(path)
                except PermissionError:
                    info["contents"] = "Permission denied"
            
            return info, 200
            
        except Exception as e:
            return {"error": f"Error accessing path '{path}': {str(e)}"}, 500