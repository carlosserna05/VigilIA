import requests
from typing import Optional
from backend.config import settings
import logging

logger = logging.getLogger(__name__)

class NotificationService:

    @staticmethod
    def send_telegram_notification(message:str, image_path:Optional[str] = None) ->bool:
        if not settings.telegram_bot_token or not settings.telegram_chat_id:
            logger.warning("Telegram no configurado. Saltando notificacion")
            return False
        try:
            url=f"https://api.telegram.org/bot{settings.telegram_bot_token}"

            if image_path:
                with open(image_path, "rb") as photo:
                    response = requests.post(
                        f"{url}/sendPhoto",
                        data={
                            "chat_id":settings.telegram_chat_id,
                            "caption": message
                        },
                        files={'photo':photo}
                        timeout=10
                    )
            else:
                response = requests.post(
                    f"{url}/sendMessage",
                    json={
                        "chat_id":settings.telegram_chat_id,
                        "text":message
                    },
                    timeout=10
                )

            if response.status_code == 200:
                logger.info(f"Telegram: Notificación enviada")
                return True
            else:
                logger.error(f"Telegram error: {response.text}")
                return False
        except Exception as e:
            logger.error(f"Error enviando Telegram: {e}")
            return False
        
    @staticmethod
    def send_firebase_notification(
        token:str,
        title:str,
        body:str,
        data:Optional[dict]=None
    ) -> bool:
        logger.info(f"Firebase (mock): {title} - {body}")
        if not settings.firebase_credentials_path:
            logger.warning("Firebase no configurado. Usando modo mock")
            return False
        try:
            #Pendiente
        return True
    
    except Exception as e:
        logger.error(f"Error enviando Firebase: {e}")
        return False

@staticmethod
def send_alert_notification(
    camera_name: str,
    alert_type: str,
    image:path: Optional[str] = None,
    use_telegram: bool=True
) -> bool:

    from datetime import datetime
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        message = f"ALERTA: {alert_type}\n Cámara: {camera_name}\n {timestamp}"
        
        if use_telegram:
            return NotificationService.send_telegram_notification(message, image_path)
        else:
            # En producción, usar Firebase
            return NotificationService.send_firebase_notification(
                token="placeholder",  # Pendiente: obtener del usuario
                title=f"Alerta en {camera_name}",
                body=alert_type,
                data={"image_path": image_path or ""}
            )