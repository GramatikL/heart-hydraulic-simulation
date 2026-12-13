# -*- coding: utf-8 -*-
"""Código original del proyecto (2022), transcrito tal cual del notebook de Google Colab.

Se conserva sin cambios como registro del trabajo entregado en el curso.
La versión revisada está en ``heart_model.py`` y las diferencias se
explican en el README (sección "Revisión 2026").

Salida original con t = 10:
    Los manómetros medirían del lado derecho 8 kPa y 179 kPa del lado izquierdo
    Las presiones realizadas son: 99 kPa del lado derecho 179 kPa del lado izquierdo.
"""

#Importar librerías (herramientas)
import math
import numpy as np
import matplotlib.pyplot as plt


def Fuera(t):

    #Pérdidas corporales totales

    I=192.2                     #Inicio en presión final
    DatosF = [I]                #Se crea un array (lista) de almacenamiento
    hA = -184.2                 #Se coloca la pérdida en la sección
    div = hA/t                  #El cambio de presión distribuido en t puntos
    suma = div                  #Contador para sumar los ciclos


    #Distribuye en t puntos los datos de la pérdida en la sección de v4 a v1
    for i in range(t):
        DatosF = np.append(DatosF,I+suma) #El inicio + el dato del contador
        suma += div

    return(DatosF)


def Derecha(t):

    #Muy parecido, pero usa t/2 puntos para la ganancia y pérdida de presión
    #en el líquido.

    #Ganancia directa del ventrículo, sección v1 a v2
    t = t/2
    I = 8
    DatosD = [I]
    hA = 48.1
    div = hA/t
    suma = div
    for i in range(int(t)):
        DatosD = np.append(DatosD,I+suma)
        suma += div

    #La presión necesaria para superar la pérdida pulmonar v2 a v3 (VENTRICULO)
    DAlt = DatosD
    hA = 43.3
    div = hA/t
    suma = div
    for i in range(int(t)):
        DAlt = np.append(DAlt,DatosD[-1]+suma)
        suma += div

    #Pérdida pulmonar, sección v2 a v3 (LIQUIDO)
    I = DatosD[-1]
    hA = -43.3
    div = hA/t
    suma = div
    for i in range(int(t)):
        DatosD = np.append(DatosD,I+suma)
        suma += div

    return(DatosD, DAlt)


def Izquierda(t,entradaD):

    #Ganancia directa del ventrículo, sección v3 a v4
    t = t/2
    I = entradaD
    DatosI = [I]
    hA = 48.1
    div = hA/t
    suma = div
    for i in range(int(t)):
        DatosI = np.append(DatosI,I+suma)
        suma += div

    #Ganancia requerida por pérdidas corporales, sección v4 a v1
    hA = 184.2 - 48.1
    div = hA/t
    for i in range(int(t)):
        DatosI = np.append(DatosI,I+suma)
        suma += div

    return(DatosI)


if __name__ == "__main__":
    t = 10 #La cantidad de puntos a utilizar

    #Llamar las funciones
    DatosF = Fuera(t)
    DatosD, DAlt = Derecha(t)
    DatosI = Izquierda(t,DatosD[-1])

    #Suma de las presiones observadas en cada punto de la tubería
    Camino = []
    Camino = np.append(Camino,DatosF)
    Camino = np.append(Camino,DatosD)
    Camino = np.append(Camino,DatosI)
    print("Los datos obtenidos de presión en kPa son:",Camino)

    #Método de graficación
    fig, ax = plt.subplots(dpi=120)
    ax.plot(Camino)
    ax.set_title("Distribución de la presión en {} puntos".format(t*3))
    ax.set_xlabel('Punto t')
    ax.set_ylabel("Presion (kPa)")
    plt.show()

    print("Los manómetros medirían del lado derecho {} kPa".format(round(DatosF[-1])) + " y {} kPa del lado izquierdo".format(round(DatosI[-1])))

    #Uso de la ganancia alternativa en el lado derecho
    VentriculoD = np.absolute(DAlt)
    VentriculoI = np.absolute(DatosI)

    fig, ax = plt.subplots(dpi=120)
    ax.plot(VentriculoD,'b-', label='Ventrículo derecho')
    ax.plot(VentriculoI,'g-', label = 'Ventrículo izquierdo')
    ax.set_title("Comparación de la presión generada en cada ventrículo con {} puntos".format(t))
    ax.set_xlabel('Punto t')
    ax.set_ylabel("Presion (kPa)")
    plt.legend(loc='upper left')
    plt.show()

    print("Las presiones realizadas son:",round(DAlt[-1])," kPa del lado derecho",round(DatosI[-1])," kPa del lado izquierdo.")
