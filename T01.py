import numpy as np
import matplotlib.pyplot as plt
#Librerias necesarias para el desarrollo del programa

x = np.arange(0, 2*np.pi, 0.01) #El valor para la variable x
y = np.sin(x) #El valor para la variable y

plt.figure(figsize=(8,4)) #Tamaño
plt.plot(x, y, linewidth=2, color='blue', label='sin(x)') #Grafica de la funcion "seno"
plt.title('Grafica de la funcion seno') #Titulo de la grafica
plt.xlabel('Angulo (en radianes)') #Etiqueta del eje x
plt.ylabel('Amplitud de la grafica de seno') #Etiqueta del eje y
plt.grid(True) 
plt.legend()
plt.show() #Resultado de la grafica

z = input ("Ingrese un valor cualquiera: ") #Se solicita al usuario que ingrese un valor para la variable z
print(f"Ingresaste el valor: {z}") #Se imprime el valor ingresado por el usuario

