import cv2
import sys
import os

def test_camera_capture(source = 0):
    print(f"\n Probando camara")
    print("=" * 50)

    cap = cv2.VideoCapture(source)

    if not cap.isOpened():
        print("ERROR: No se pudo abrir la cámara")
        return False
    
    
    print("Cámara abierta correctamente")

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))

    print(f"Resolución: {width} x {height}")
    print(f"FPS: {fps}")
    
    ret, frame = cap.read()

    if ret:
        print(f"Frame capturado: {frame.shape}")

        output_path = "test_frame.jpg"
        cv2.imwrite(output_path, frame)
        print(f"Frame guardado como: {output_path}")
    else: 
        print("No se pudo capturar frame")

    cap.release()
    return ret

def test_face_detection(image_path="test_frame.jpg"):
    print(f"\n Probando detección facial...")
    print("=" * 50)

    if not os.path.exists(image_path):
        print(f"Imagen no encontrada: {image_path}")
        return False
    
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )

    if face_cascade.empty():
        print("No se pudo cargar el clasificador Haar Cascade")
        return False
    
    print("Clasificador cargado correctamente")

    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor = 1.1,
        minNeighbors = 5,
        minSize = (30,30)
    )

    print(f"Rostro detectados: {len(faces)}")

    if len(faces) > 0:
        for(x,y,w,h) in faces:
            cv2.rectangle(img,(x,y), (x+w, y+h), (0,255,0),2)
            cv2.putText(img, "Face", (x,y-10),cv2.FONT_HERSHEY_SIMPLEX, 0.5,(0,255,0),2)

        output_path = "test_detection.jpg"
        cv2.imwrite(output_path, img)
        print(f"Resultado guardado como: {output_path}")
        return True
    else:
        print("No se detectaron rostros")
        print("Consejos: ")
        print("- Asegúrate de estar frente a la cámara")
        print("- Mejora la iluminación")
        print("- Acércate más a la cámara")
        return False
    
def test_full_system():
    print(f"\n Probando sistema completo...")
    print("=" * 50)

    try:
        from backend.services.detection import FaceDetector
        from backend.services.camera_manager import CameraManager

        #Test 1: FaceDetector
        print("\n Probando FaceDetector...")
        detector = FaceDetector()

        success, num_faces, image_path = detector.process_camera_frame(
            camera_source =0,
            save_path="test_full_system.jpg"
        )

        if success:
            print(f"FaceDetector funcionando: {num_faces} rostro(s) detectado(s)")
        else:
            print("FaceDetector falló")
            return False
        
        #Test 2: Camera Manager
        print("\n Probando CameraManager...")
        manager = CameraManager()

        if manager.connect_camera(camera_id=1, source=0):
            print("CameraManager conectado a cámara")

            info = manager.get_camera_info(1)
            if info:
                print(f"Info de cámara: {info['width']}x{info['height']} @ {info['fps']} FPS")

            if manager.is_camera_alive(1):
                print("Cámara esta respondiendo")

            manager.disconnect_camera(1)
            print("Cámara desconectada correctamente")
        else:
            print("CameraManager falló al conectar")
            return False
        
        print("\n" + "=" * 50)
        print("Sistema completo funcionando")
        print("=" * 50)
        return True
    
    except ImportError as e:
        print(f"Error importando módulos: {e}")
        print("Asegurar que se encuentre en la raíz del proyecto")
        return False
    except Exception as e:
        print(f"Error en sistema: {e}")
        return False
    

def main():
    print("\n" + "=" * 50)
    print("VALIDACIÓN DE SISTEMA VigilIA")
    print("=" * 50)

    #Test 1: Captura de cámara
    camera_ok = test_camera_capture(0)

    if not camera_ok:
        print("\nPrueba de cámara falló")
        print("\n¿Quieres probar con una cámara IP? (s/n)")
        response = input().lower()
        if response == 's':
            rtsp_url = input("Ingresa URL RTSP: ")
            camera_ok = test_camera_capture(rtsp_url)
    

    #Test 2: Detección facial
    if camera_ok:
        detection_ok = test_face_detection()
        
        #Test 3: Sistema completo
        if detection_ok:
            print("\nQuieres probar el sistema completo? (s/n)")
            response = input().lower()
            if response == 's':
                test_full_system()
        
        if detection_ok:
            print("\n"+"=" * 50)
            print("TODAS LAS PRUBEAS BÁSICAS PASARON")
            print("="*50)
            print("Próximo paso: Ejecutar backend con 'uvicorn backend.main:app --reload'")
        else:
            print("\nCámara funciona pero no se detectaron rostros")
            print("Verifica la iluminación y posición")
    else:
        print("\nNo se pudo validar el sistema")
        print("Revisa la configuración de la cámara")

if __name__ == "__main__":
    main()
    