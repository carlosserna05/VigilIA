import cv2
from typing import Optional, Dict
import threading
import time
import logging

logger = logging.getLogger(__name__)

class CameraManager:
    def __init__(self):
        self.active_cameras: Dict[int, cv2.VideoCapture] = {}
        self.camera_threads: Dict[int, threading.Thread] = {}
        self.running = False
        logger.info("CameraManager incializando")

    def connect_camera(self, camera_id: int, source) -> bool:
        try:
            cap= cv2.VideoCapture(source)

            if not cap.isOpened():
                logger.error(f"No se pudo conectar a cámara {camera_id}: {source}")
                return False
            self.active_cameras[camera_id] =cap
            logger.info(f"Cámara {camera_id} conectada: {source}")

            return True
        
        except Exception as e:
            logger.error(f"Error conectando cámara {camera_id}: {e}")
            return False
        
    def disconnect_camera(self, camera_id: int) -> bool:
        if camera_id in self.active_cameras:
            self.active_cameras[camera_id].release()
            del self.active_cameras[camera_id]
            logger.info(f"Cámara {camera_id} desconectada")
            return True
        else:
            logger.warning(f"Cámara {camera_id} no estaba conectada")
            return False
        
    def get_frame(self, camera_id: int) -> Optional[tuple]:
        if camera_id not in self.active_cameras:
            logger.error(f"Cámara {camera_id} no esta conectada")
            return None
        
        try:
            cap = self.active_cameras[camera_id]
            ret, frame = cap.read()

            if ret:
                return ret, frame
            else:
                logger.warning(f"No se pudo leer frame de cámara {camera_id}")
                return None
            
        except Exception as e:
            logger.error(f"Error leyendo frame de cámara {camera_id}: {e}")
            return None
        
    def is_camera_alive(self, camera_id: int) -> bool:
        if camera_id not in self.active_cameras:
            return False
        
        result = self.get_frame(camera_id)
        return result is not None
    
    def get_camera_info(self, camera_id: int) -> Optional[dict]:
        if camera_id not in self.active_cameras:
            return None
        
        cap = self.active_cameras[camera_id]

        info = {
            "cameras_id": camera_id,
            "is_opened": cap.isOpened(),
            "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            "fps": int(cap.get(cv2.CAP_PROP_FPS)),
        }

        return info
    def start_monitoring(self, camera_id: int, callback, interval: int=10):
        def monitor_loop():
            logger.info(f"Iniciando monitoreo de cámara {camera_id}")

            while self.running and camera_id in self.active_cameras:
                result = self.get_frame(camera_id)

                if result:
                    ret, frame = result
                    if ret:
                        callback(camera_id, frame)
                time.sleep(interval)

            logger.info(f"Monitoreo de cámara {camera_id} detenido")
        self.running = True
        thread = threading.Thread(target=monitor_loop, daemon=True)
        self.camera_threads[camera_id] = thread
        thread.start()

    def stop_monitoring(self, camera_id: int):
        if camera_id in self.camera_threads:
            logger.info(f"Deteniendo monitoreo de cámara {camera_id}")
            self.running=False

            self.camera_threads[camera_id].join(timeout=5)
            del self.camera_threads[camera_id]

    def disconnect_all(self):
        logger.info("Desconectando todas las cámaras")

        self.running = False
        for camera_id in list(self.camera_threads.keys()):
            self.stop_monitoring(camera_id)

        for camera_id in list(self.active_cameras.keys()):
            self.disconnect_camera(camera_id)

        logger.info("Todas las cámaras desconectadas")

