import time
import os
import mss
import mss.tools
import pyautogui

def capture_book(output_folder, num_pages):
    print(f"Starting capture to {output_folder} for {num_pages} pages...")
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        
    print("Presiona ENTER aquí en la terminal cuando estés listo para comenzar la cuenta regresiva...")
    input()
    
    print("\n¡Cuenta regresiva iniciada! Cambia YA a la ventana de Kindle y déjala en pantalla completa.")
    print("Por favor no muevas el mouse ni toques el teclado mientras dura el proceso.\n")
    
    for t in range(15, 0, -1):
        print(f"Capturando en {t} segundos...", end='\r')
        time.sleep(1)
        
    print("\n\n¡Iniciando captura ahora!               ")
    
    with mss.mss() as sct:
        monitor = sct.monitors[0]  # Capture whole screen
        prev_rgb = None
        
        # Le ponemos un límite alto de páginas por si acaso (ej. 1000)
        for i in range(1, num_pages + 1):
            print(f"--- Capturing page {i}/{num_pages} ---")
            
            img_path = os.path.join(output_folder, f"page_{i:04d}.png")
            
            # Take screenshot
            sct_img = sct.grab(monitor)
            current_rgb = sct_img.rgb
            
            # Auto-stop: si esta captura es exactamente igual a la anterior, 
            # significa que ya no avanza la página.
            if prev_rgb == current_rgb:
                print("\n¡ALERTA! La pantalla ya no cambió de la página anterior.")
                print("Se asume que llegamos al final del libro. Deteniendo el proceso...")
                # Como la actual es duplicada, la borramos para no tenerla repetida
                break
                
            prev_rgb = current_rgb
            
            mss.tools.to_png(current_rgb, sct_img.size, output=img_path)
            
            # Press Right Arrow to change page
            pyautogui.press('right')
            
            # Wait for page turn animation/loading to finish
            time.sleep(0.8)

    print(f"Capture complete! Saved {num_pages} images to {output_folder}")

if __name__ == "__main__":
    # Le ponemos un número alto (1000), pero se detendrá inteligentemente 
    # cuando termine el libro sin importar la cantidad real.
    capture_book("/home/pablo/Documentos/david-mullen-books/raw_pages", 1000)
