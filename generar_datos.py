#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador de Archivo de Palabras Aleatorias para Hadoop MapReduce
Genera un archivo de texto con palabras aleatorias de tamaño >= 1GB

Autor: Laboratorio Hadoop
Fecha: Noviembre 2025
"""

import random
import string
import os
from datetime import datetime

def generar_palabra_aleatoria(min_len=3, max_len=12):
    """
    Genera una palabra aleatoria de longitud variable.
    
    Args:
        min_len: Longitud mínima de la palabra
        max_len: Longitud máxima de la palabra
    
    Returns:
        str: Palabra aleatoria en minúsculas
    """
    longitud = random.randint(min_len, max_len)
    return ''.join(random.choices(string.ascii_lowercase, k=longitud))

def generar_linea(num_palabras_por_linea=10):
    """
    Genera una línea con varias palabras separadas por espacios.
    
    Args:
        num_palabras_por_linea: Número de palabras por línea
    
    Returns:
        str: Línea con palabras aleatorias
    """
    palabras = [generar_palabra_aleatoria() for _ in range(num_palabras_por_linea)]
    return ' '.join(palabras) + '\n'

def generar_archivo_palabras(nombre_archivo='palabras_1gb.txt', tamano_gb=1.0):
    """
    Genera un archivo de texto con palabras aleatorias del tamaño especificado.
    
    Args:
        nombre_archivo: Nombre del archivo de salida
        tamano_gb: Tamaño objetivo en GB
    """
    tamano_objetivo = int(tamano_gb * 1024 * 1024 * 1024)  # Convertir GB a bytes
    tamano_actual = 0
    lineas_escritas = 0
    
    print(f"🚀 Iniciando generación de archivo: {nombre_archivo}")
    print(f"📊 Tamaño objetivo: {tamano_gb} GB ({tamano_objetivo:,} bytes)")
    print(f"⏰ Hora de inicio: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    
    inicio = datetime.now()
    
    try:
        with open(nombre_archivo, 'w', encoding='utf-8', buffering=8192*1024) as archivo:
            while tamano_actual < tamano_objetivo:
                # Generar línea con 10-15 palabras aleatorias
                num_palabras = random.randint(10, 15)
                linea = generar_linea(num_palabras)
                
                archivo.write(linea)
                tamano_actual += len(linea.encode('utf-8'))
                lineas_escritas += 1
                
                # Mostrar progreso cada 10 millones de líneas
                if lineas_escritas % 10000000 == 0:
                    porcentaje = (tamano_actual / tamano_objetivo) * 100
                    mb_actual = tamano_actual / (1024 * 1024)
                    print(f"✓ Progreso: {porcentaje:.1f}% | {mb_actual:.1f} MB | {lineas_escritas:,} líneas")
        
        # Estadísticas finales
        fin = datetime.now()
        duracion = (fin - inicio).total_seconds()
        tamano_final_mb = os.path.getsize(nombre_archivo) / (1024 * 1024)
        tamano_final_gb = tamano_final_mb / 1024
        
        print("-" * 60)
        print(f"✅ Archivo generado exitosamente!")
        print(f"📁 Nombre: {nombre_archivo}")
        print(f"📏 Tamaño final: {tamano_final_gb:.2f} GB ({tamano_final_mb:.2f} MB)")
        print(f"📝 Líneas totales: {lineas_escritas:,}")
        print(f"⏱️  Tiempo de generación: {duracion:.2f} segundos ({duracion/60:.2f} minutos)")
        print(f"🚀 Velocidad: {tamano_final_mb/duracion:.2f} MB/s")
        print(f"⏰ Hora de finalización: {fin.strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 60)
        
        # Mostrar primeras líneas como muestra
        print("\n📄 Primeras 5 líneas del archivo (muestra):")
        with open(nombre_archivo, 'r', encoding='utf-8') as f:
            for i, linea in enumerate(f):
                if i >= 5:
                    break
                print(f"  {i+1}. {linea.strip()}")
        
        print("\n✨ ¡Listo para subir a HDFS!")
        print(f"\n💡 Próximo paso:")
        print(f"   docker exec -it namenode bash")
        print(f"   hdfs dfs -mkdir -p /data")
        print(f"   hdfs dfs -put {nombre_archivo} /data/")
        
    except Exception as e:
        print(f"❌ Error al generar el archivo: {e}")
        raise

if __name__ == "__main__":
    print("=" * 60)
    print("  GENERADOR DE PALABRAS ALEATORIAS PARA HADOOP MAPREDUCE")
    print("  Universidad Central del Ecuador - Laboratorio Hadoop")
    print("=" * 60)
    print()
    
    # Configuración
    NOMBRE_ARCHIVO = 'palabras_1gb.txt'
    TAMANO_GB = 1.1  # Generar 1.1 GB para asegurar que sea mayor a 1GB
    
    # Generar archivo
    generar_archivo_palabras(NOMBRE_ARCHIVO, TAMANO_GB)
    
    print("\n" + "=" * 60)
