import numpy as np
import matplotlib.pyplot as plt
import sounddevice as sd
import soundfile as sf
from scipy.signal import welch, windows

# Menú principal
opcion = 0
while opcion != 5:
    # opcion = input('Seleccione una opción:\n 1. Grabar audio\n 2. Reproducir audio n 3. Graficar audio\n 4. Salir\n')
    # Menú de opciones
    print('Seleccione una opción:')
    print('1. Grabar')
    print('2. Reproducir')
    print('3. Graficar')
    print('4. Graficar densidad')
    print('5. Salir')
    
    try:
        opcion = int(input('Ingrese su elección: '))
    except ValueError:
        opcion = 0

    if opcion == 1:
        # Grabación de audio
        try:
            duracion = float(input('Ingrese la duración de la grabación en segundos: '))
            print('Comenzando la grabación...')
            fs = 44100  # Frecuencia de muestreo estándar
            data = sd.rec(int(duracion * fs), samplerate=fs, channels=1)
            sd.wait()
            print('Grabación finalizada.')
            sf.write('audio.wav', data, fs)
            print('Archivo de audio grabado correctamente.')
        except Exception:
            print('Error al grabar el audio.')

    elif opcion == 2:
        # Reproducción de audio
        try:
            data, fs = sf.read('audio.wav')
            sd.play(data, fs)
            sd.wait()
        except Exception:
            print('Error al reproducir el audio.')

    elif opcion == 3:
        # Gráfico de audio
        try:
            data, fs = sf.read('audio.wav')
            tiempo = np.linspace(0, len(data) / fs, len(data))
            plt.figure()
            plt.plot(tiempo, data)
            plt.xlabel('Tiempo (s)')
            plt.ylabel('Amplitud')
            plt.title('Audio')
            plt.show()
        except Exception:
            print('Error al graficar el audio.')

    elif opcion == 4:
        # Graficando espectro de frecuencia
        try:
            print('Graficando espectro de frecuencia...')
            audio, Fs = sf.read('audio.wav')  # Lee la señal desde el archivo .wav
            N = len(audio)  # Número de muestras de la señal
            ventana = windows.hann(N)  # Ventana de Hann
            f, Sxx = welch(audio, fs=Fs, window=ventana, noverlap=0, nperseg=N)  # Densidad espectral de potencia
            
            plt.figure()
            plt.plot(f, 10 * np.log10(Sxx))  # Grafica el espectro de frecuencia en dB
            plt.xlabel('Frecuencia (Hz)')
            plt.ylabel('Densidad espectral de potencia (dB/Hz)')
            plt.title('Espectro de frecuencia de la señal grabada')
            plt.show()
        except Exception:
            print('Error al graficar el audio.')

    elif opcion == 5:
        # Salir
        print('Saliendo del programa...')

    else:
        print('Opción no válida.')