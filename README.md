# Documentación del Proyecto - Laboratorio Hadoop

## 📋 Objetivo del Laboratorio

El objetivo principal de este laboratorio es implementar y comprender el funcionamiento de un **cluster de Apache Hadoop** utilizando contenedores Docker. Este proyecto permite:

1. **Instalar y configurar** un entorno distribuido de Hadoop con 1 NameNode y 2 DataNodes
2. **Comprender la arquitectura** de HDFS (Hadoop Distributed File System) y YARN
3. **Practicar operaciones** básicas con el sistema de archivos distribuido
4. **Ejecutar trabajos MapReduce** para procesamiento de datos en paralelo
5. **Experimentar con Big Data** mediante la creación y análisis de archivos de gran tamaño

---

## 🏗️ Arquitectura del Cluster

El cluster está compuesto por:

- **1 NameNode**: Nodo maestro que gestiona el sistema de archivos y coordina recursos
- **2 DataNodes**: Nodos trabajadores que almacenan datos y ejecutan tareas
- **Replicación**: Factor de replicación = 2 (cada bloque se replica en ambos datanodes)
- **Capacidad Total**: ~1.97 TB (distribuidos entre los datanodes)

---

## 📁 Estructura del Proyecto

```
Hadoop/
│
├── docker-compose.yml          # Orquestación de contenedores
├── Dockerfile                  # Imagen base de Hadoop
├── Manual - lab1.txt          # Manual del laboratorio
├── COMANDOS_HADOOP.md         # Guía de comandos de administración
│
└── hadoop-conf/               # Configuraciones de Hadoop
    ├── core-site.xml          # Configuración principal
    ├── hdfs-site.xml          # Configuración de HDFS
    ├── yarn-site.xml          # Configuración de YARN
    ├── hadoop-env.sh          # Variables de entorno
    ├── workers                # Lista de nodos trabajadores
    └── log4j.properties       # Configuración de logs
```

---

## 📄 Descripción Detallada de Archivos

### 🐳 `docker-compose.yml`

**Función:** Orquestador de servicios Docker que define y levanta el cluster completo.

**Contenido:**
- **Servicios definidos:**
  - `namenode`: Contenedor del NameNode (maestro)
  - `datanode1`: Primer DataNode (trabajador)
  - `datanode2`: Segundo DataNode (trabajador)

- **Puertos expuestos:**
  - `9870`: Interfaz web de HDFS NameNode
  - `9000`: Puerto IPC del NameNode para comunicación con DataNodes
  - `8088`: Interfaz web de YARN ResourceManager

- **Volúmenes:**
  - `namenode_data`: Persistencia de metadatos del NameNode
  - `datanode1_data`: Almacenamiento de bloques del DataNode 1
  - `datanode2_data`: Almacenamiento de bloques del DataNode 2

- **Red:**
  - `hadoop_network`: Red bridge privada para comunicación entre contenedores

**Por qué es importante:** Permite levantar todo el cluster con un solo comando (`docker compose up -d`) y garantiza que los contenedores puedan comunicarse entre sí.

---

### 🐋 `Dockerfile`

**Función:** Define la imagen Docker personalizada de Hadoop con todas las dependencias necesarias.

**Contenido:**
- **Base:** Ubuntu 22.04
- **Java:** OpenJDK 11 (requerido por Hadoop)
- **Hadoop:** Versión 3.4.2 descargada desde Apache
- **SSH:** Configurado para comunicación sin contraseña entre nodos
- **Herramientas:** wget, vim, rsync, net-tools, iputils-ping

**Proceso de construcción:**
1. Descarga e instala Hadoop 3.4.2
2. Configura SSH con claves públicas/privadas
3. Establece variables de entorno de Hadoop
4. Copia configuraciones personalizadas
5. Crea script de inicio automático

**Por qué es importante:** Proporciona un entorno consistente y replicable para todos los nodos del cluster.

---

### ⚙️ Carpeta `hadoop-conf/`

Contiene todos los archivos de configuración que personalizan el comportamiento del cluster Hadoop.

---

#### `core-site.xml`

**Función:** Configuración principal de Hadoop que define parámetros globales.

**Parámetros clave:**
```xml
fs.defaultFS = hdfs://namenode:9000
```
- Define la URI del sistema de archivos por defecto (HDFS)
- Indica que el NameNode está en el host `namenode` puerto `9000`

```xml
dfs.namenode.rpc-bind-host = 0.0.0.0
```
- Permite que el NameNode escuche conexiones desde cualquier interfaz de red
- **Crítico** para que los DataNodes puedan conectarse desde otros contenedores

```xml
hadoop.tmp.dir = /tmp/hadoop
```
- Directorio temporal para archivos intermedios de Hadoop

**Por qué es importante:** Sin esta configuración correcta, los DataNodes no pueden encontrar ni conectarse al NameNode.

---

#### `hdfs-site.xml`

**Función:** Configuración específica del sistema de archivos distribuido HDFS.

**Parámetros clave:**
```xml
dfs.replication = 2
```
- Número de réplicas de cada bloque de datos
- Con 2 DataNodes, cada bloque se replica en ambos para alta disponibilidad

```xml
dfs.namenode.name.dir = file:///hadoop/dfs/name
```
- Directorio donde el NameNode almacena metadatos del sistema de archivos
- Contiene información sobre la estructura de directorios y ubicación de bloques

```xml
dfs.datanode.data.dir = file:///hadoop/dfs/data
```
- Directorio donde los DataNodes almacenan los bloques de datos reales

```xml
dfs.permissions.enabled = false
```
- Desactiva permisos HDFS para simplificar el laboratorio

```xml
dfs.webhdfs.enabled = true
```
- Habilita la interfaz web para navegar HDFS visualmente

**Por qué es importante:** Define cómo se almacenan, replican y distribuyen los datos en el cluster.

---

#### `yarn-site.xml`

**Función:** Configuración de YARN (Yet Another Resource Negotiator) para gestión de recursos y ejecución de trabajos MapReduce.

**Parámetros clave:**
```xml
yarn.resourcemanager.hostname = namenode
```
- Indica que el ResourceManager se ejecuta en el nodo `namenode`

```xml
yarn.resourcemanager.bind-host = 0.0.0.0
yarn.resourcemanager.webapp.address = 0.0.0.0:8088
```
- Permite acceso a la interfaz web de YARN desde fuera del contenedor

```xml
yarn.nodemanager.aux-services = mapreduce_shuffle
```
- Habilita el servicio de shuffle necesario para trabajos MapReduce
- El shuffle redistribuye datos entre las fases Map y Reduce

```xml
yarn.nodemanager.resource.memory-mb = 2048
yarn.scheduler.maximum-allocation-mb = 2048
```
- Asigna 2GB de memoria para ejecutar contenedores de aplicaciones
- Limita el máximo de memoria que puede solicitar una aplicación

```xml
yarn.nodemanager.vmem-check-enabled = false
```
- Desactiva verificación de memoria virtual (evita errores en Docker)

**Por qué es importante:** YARN es el corazón de la ejecución de trabajos en Hadoop. Sin esta configuración, MapReduce no funcionará.

---

#### `workers`

**Función:** Lista simple de nodos que actuarán como DataNodes y NodeManagers.

**Contenido:**
```
datanode1
datanode2
```

**Por qué es importante:** 
- Cuando se ejecuta `start-dfs.sh`, Hadoop lee este archivo para saber a qué nodos debe conectarse vía SSH para iniciar los DataNodes
- Debe tener finales de línea Unix (LF), no Windows (CRLF)

---

#### `hadoop-env.sh`

**Función:** Define variables de entorno para la ejecución de procesos Hadoop.

**Variables clave:**
```bash
JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
```
- Ubicación de la instalación de Java

```bash
HDFS_NAMENODE_USER=root
HDFS_DATANODE_USER=root
YARN_RESOURCEMANAGER_USER=root
YARN_NODEMANAGER_USER=root
```
- Usuarios con los que se ejecutan los servicios (root para simplificar en Docker)

```bash
HDFS_NAMENODE_OPTS="-Xmx1024m"
HDFS_DATANODE_OPTS="-Xmx512m"
```
- Opciones de JVM: asigna 1GB de memoria al NameNode y 512MB a cada DataNode

```bash
HADOOP_SSH_OPTS="-o StrictHostKeyChecking=no"
```
- Desactiva verificación estricta de SSH para evitar prompts interactivos

**Por qué es importante:** Sin estas variables, los servicios de Hadoop no sabrían qué versión de Java usar ni con qué permisos ejecutarse.

---

#### `log4j.properties`

**Función:** Configuración del sistema de logging de Hadoop.

**Parámetros:**
```properties
hadoop.root.logger=INFO, console
```
- Nivel de log INFO (mensajes informativos y superiores)
- Salida por consola

```properties
log4j.logger.org.apache.hadoop=INFO
```
- Nivel de logging específico para componentes de Hadoop

**Por qué es importante:** 
- Permite diagnosticar problemas viendo logs de los servicios
- En este proyecto hay un error de configuración que genera warnings (no crítico para funcionamiento básico)

---

### 📖 `Manual - lab1.txt`

**Función:** Documento guía del laboratorio con instrucciones paso a paso.

**Contenido:**
- Introducción teórica a Hadoop
- Características fundamentales (HDFS, MapReduce, YARN)
- Requisitos previos
- Pasos de instalación y configuración
- Comandos básicos de HDFS
- Tareas a realizar:
  - Generar archivo de 1GB con palabras aleatorias
  - Subir a HDFS
  - Ejecutar MapReduce para conteo de palabras
  - Documentar el proceso

**Por qué es importante:** Es la guía oficial del laboratorio que define los objetivos y entregables.

---

### 📘 `COMANDOS_HADOOP.md`

**Función:** Guía de referencia rápida con comandos para administrar el cluster.

**Contenido:**
- Comandos para iniciar/detener el cluster
- Comandos de verificación de estado
- Enlaces a interfaces web
- Comandos de troubleshooting
- Notas importantes de seguridad

**Por qué es importante:** Facilita la operación diaria del cluster sin tener que memorizar comandos complejos.

---

## 🔄 Flujo de Trabajo del Proyecto

1. **Construcción de imagen:**
   ```bash
   docker build -t hadoop-custom-image .
   ```

2. **Levantamiento del cluster:**
   ```bash
   docker compose up -d
   ```

3. **Inicialización de servicios:**
   ```bash
   docker exec -it namenode bash
   hdfs namenode -format
   start-dfs.sh
   start-yarn.sh
   ```

4. **Verificación:**
   - Web UI: http://localhost:9870 y http://localhost:8088
   - Comando: `hdfs dfsadmin -report`

5. **Uso:**
   - Crear directorios: `hdfs dfs -mkdir /input`
   - Subir archivos: `hdfs dfs -put archivo.txt /input`
   - Ejecutar MapReduce para procesar datos

---

## 🎯 Resultados Esperados

- **Cluster funcional** con 1 NameNode y 2 DataNodes activos
- **Capacidad total:** ~1.97 TB distribuida
- **Replicación:** 2x (cada dato en ambos datanodes)
- **Interfaces web** accesibles para monitoreo
- **Capacidad de ejecutar** trabajos MapReduce para análisis de datos

---

## 📊 Próximos Pasos (Tareas del Laboratorio)

1. ✅ Cluster Hadoop configurado y funcionando
2. ✅ Generar archivo de 1GB con palabras aleatorias
3. ✅ Crear directorio en HDFS y subir archivo
4. ✅ Ejecutar MapReduce para conteo de palabras
5. ⏳ Documentar proceso completo con capturas de pantalla
6. ⏳ Agregar marco teórico de Hadoop
7. ⏳ Explicar cada comando utilizado

---

## 📚 Marco Teórico de Apache Hadoop

### ¿Qué es Apache Hadoop?

**Apache Hadoop** es un framework de software de código abierto que permite el procesamiento distribuido de grandes conjuntos de datos a través de clusters de computadoras utilizando modelos de programación simples. Fue desarrollado por Doug Cutting y Mike Cafarella en 2005, inspirándose en los papers de Google sobre MapReduce y Google File System (GFS).

### Características Principales

#### 1. **Escalabilidad Horizontal**
Hadoop puede escalar desde un solo servidor hasta miles de máquinas, cada una ofreciendo capacidad de cómputo y almacenamiento local. El sistema detecta y maneja fallos en la capa de aplicación, permitiendo un servicio altamente disponible sobre un cluster de computadoras.

#### 2. **Tolerancia a Fallos**
Los datos se replican automáticamente en múltiples nodos (por defecto 3 réplicas). Si un nodo falla, el sistema automáticamente redistribuye las tareas y recupera los datos de las réplicas.

#### 3. **Procesamiento Distribuido**
El procesamiento se lleva a cabo donde residen los datos, minimizando el movimiento de información a través de la red y maximizando el rendimiento.

#### 4. **Economía de Costos**
Hadoop puede ejecutarse sobre hardware común (commodity hardware), reduciendo significativamente los costos de infraestructura comparado con soluciones propietarias.

---

### Componentes Principales de Hadoop

#### 🗄️ **HDFS (Hadoop Distributed File System)**

**Definición:** Sistema de archivos distribuido diseñado para almacenar archivos muy grandes con patrones de acceso de streaming, corriendo sobre clusters de hardware común.

**Arquitectura:**

- **NameNode (Nodo Maestro):**
  - Gestiona el espacio de nombres del sistema de archivos
  - Mantiene el árbol del sistema de archivos y los metadatos
  - Conoce la ubicación de todos los bloques de datos
  - No almacena los datos reales
  - Punto único de fallo (puede tener NameNode secundario para backup)

- **DataNode (Nodos Trabajadores):**
  - Almacenan los bloques de datos reales
  - Reportan periódicamente al NameNode sobre los bloques que almacenan
  - Ejecutan operaciones de lectura/escritura según instrucciones del NameNode
  - Múltiples DataNodes pueden coexistir en el mismo nodo físico

**Características de HDFS:**
- Archivos divididos en bloques (por defecto 128 MB o 256 MB)
- Cada bloque se replica en múltiples nodos (factor de replicación configurable)
- Optimizado para escritura única, múltiples lecturas
- Diseñado para manejar archivos grandes (GB a TB)

**Ventajas:**
- Alta tolerancia a fallos
- Alto throughput de acceso a datos
- Escalable a petabytes de datos
- Portabilidad entre plataformas heterogéneas

**Desventajas:**
- No apto para baja latencia en acceso a datos
- Ineficiente para muchos archivos pequeños
- No soporta modificaciones arbitrarias de archivos

---

#### 🔄 **MapReduce**

**Definición:** Modelo de programación para procesamiento y generación de grandes conjuntos de datos con un algoritmo paralelo y distribuido.

**Fases del Proceso:**

1. **Fase Map (Mapeo):**
   - Procesa los datos de entrada y los convierte en pares clave-valor
   - Se ejecuta en paralelo en múltiples nodos
   - Cada mapper procesa una porción de los datos

2. **Fase Shuffle (Reorganización):**
   - Agrupa todos los valores asociados con la misma clave
   - Redistribuye los datos entre los nodos reducers
   - Ordena las claves para optimizar el procesamiento

3. **Fase Reduce (Reducción):**
   - Procesa los valores agrupados por clave
   - Genera el resultado final
   - Se ejecuta en paralelo en múltiples nodos

**Ejemplo - WordCount:**
```
Entrada: "Hola mundo Hola Hadoop"

Map: 
  (Hola, 1), (mundo, 1), (Hola, 1), (Hadoop, 1)

Shuffle:
  (Hadoop, [1]), (Hola, [1,1]), (mundo, [1])

Reduce:
  (Hadoop, 1), (Hola, 2), (mundo, 1)
```

**Ventajas:**
- Abstracción simple para programadores
- Procesamiento paralelo automático
- Balanceo de carga automático
- Recuperación ante fallos transparente

---

#### 🎯 **YARN (Yet Another Resource Negotiator)**

**Definición:** Sistema de gestión de recursos del cluster que permite múltiples motores de procesamiento de datos (batch, interactivo, en tiempo real, streaming) para manejar datos almacenados en HDFS.

**Componentes:**

1. **ResourceManager (RM):**
   - Gestiona la asignación de recursos en el cluster
   - Componente maestro que arbitra recursos entre aplicaciones
   - Conoce la disponibilidad de recursos en todos los nodos

2. **NodeManager (NM):**
   - Agente por nodo que gestiona recursos locales
   - Monitorea el uso de recursos (CPU, memoria, disco, red)
   - Reporta al ResourceManager

3. **ApplicationMaster (AM):**
   - Por aplicación, negocia recursos con ResourceManager
   - Trabaja con NodeManagers para ejecutar y monitorear tareas

4. **Container:**
   - Unidad de asignación de recursos
   - Encapsula recursos (CPU, memoria, disco, red)
   - Supervisado por NodeManager

**Ventajas:**
- Mejor utilización de recursos
- Soporte para múltiples frameworks
- Escalabilidad mejorada
- Compatibilidad hacia atrás con MapReduce

---

### Conceptos Clave

#### **Bloque (Block)**
Unidad mínima de almacenamiento en HDFS. Los archivos se dividen en bloques de tamaño fijo (128 MB por defecto). Permite:
- Almacenar archivos más grandes que cualquier disco individual
- Simplificar la gestión de almacenamiento
- Facilitar la replicación y tolerancia a fallos

#### **Replicación**
Cada bloque se copia en múltiples nodos (factor de replicación = 3 por defecto). Proporciona:
- Tolerancia a fallos de hardware
- Alta disponibilidad de datos
- Mejora en el rendimiento de lectura (lectura desde réplica más cercana)

#### **Rack Awareness**
HDFS tiene conocimiento de la topología de red del cluster:
- Primera réplica: mismo nodo que el cliente
- Segunda réplica: nodo diferente en el mismo rack
- Tercera réplica: nodo en rack diferente
- Optimiza ancho de banda y mejora tolerancia a fallos

#### **Heartbeat**
Señal periódica que los DataNodes envían al NameNode para:
- Indicar que están funcionando correctamente
- Reportar capacidad de almacenamiento
- Reportar transferencias de datos en progreso

#### **Namespace**
Jerarquía tradicional de archivos y directorios que mantiene el NameNode:
- Estructura similar a sistemas de archivos Unix/Linux
- Soporta permisos de usuario y grupo
- Cuotas de espacio y número de archivos

---

## 🧪 Ejecución del Laboratorio - Paso a Paso

### Paso 1: Generación de Archivo de Palabras Aleatorias (1GB)

#### **Comando:**
```bash
python generar_datos.py
```

**¿Qué hace?**
Ejecuta un script Python que genera un archivo de texto con palabras aleatorias de aproximadamente 1.1 GB.

**¿Por qué se utiliza?**
- Crear un conjunto de datos de prueba lo suficientemente grande para demostrar las capacidades de procesamiento distribuido de Hadoop
- Simular un escenario real de Big Data donde se procesan archivos de gran tamaño
- Generar datos estructurados (palabras) ideales para el análisis con MapReduce WordCount

**¿Para qué sirve?**
- Probar la capacidad de HDFS para almacenar archivos grandes
- Validar la distribución de bloques entre DataNodes
- Medir el rendimiento de MapReduce con datos voluminosos

**Resultado esperado:**
- Archivo `palabras_1gb.txt` de 1.11 GB
- Aproximadamente 11 millones de líneas
- Palabras aleatorias de 3-12 caracteres

**[IMAGEN: Captura de pantalla de la ejecución del script generador_datos.py mostrando el progreso y estadísticas finales]**

---

### Paso 2: Iniciar el Cluster Hadoop

#### **Comando 1: Levantar contenedores**
```powershell
docker compose up -d
```

**¿Qué hace?**
Inicia todos los contenedores Docker definidos en `docker-compose.yml` en modo "detached" (segundo plano).

**¿Por qué se utiliza?**
- Crear la infraestructura del cluster de forma automatizada
- Garantizar que namenode, datanode1 y datanode2 estén en la misma red
- Montar los volúmenes de persistencia de datos

**¿Para qué sirve?**
Proporcionar el entorno de ejecución para Hadoop con todos sus componentes distribuidos.

**[IMAGEN: Captura de pantalla del comando docker compose up -d mostrando los contenedores iniciados]**

---

#### **Comando 2: Iniciar servicios HDFS y YARN**
```bash
docker exec -it namenode bash -c "start-dfs.sh && start-yarn.sh"
```

**¿Qué hace?**
- `docker exec`: Ejecuta un comando dentro de un contenedor en ejecución
- `-it`: Modo interactivo con terminal
- `start-dfs.sh`: Script que inicia NameNode, SecondaryNameNode y DataNodes
- `start-yarn.sh`: Script que inicia ResourceManager y NodeManagers

**¿Por qué se utiliza?**
Los servicios de Hadoop no se inician automáticamente al levantar los contenedores, deben iniciarse manualmente.

**¿Para qué sirve?**
- Activar el sistema de archivos distribuido (HDFS)
- Activar el gestor de recursos (YARN) para ejecutar trabajos MapReduce
- Establecer comunicación entre NameNode y DataNodes

**[IMAGEN: Captura de pantalla del inicio de servicios HDFS y YARN]**

---

#### **Comando 3: Verificar servicios activos**
```bash
docker exec -it namenode bash -c "jps"
```

**¿Qué hace?**
`jps` (Java Process Status) muestra todos los procesos Java en ejecución en el nodo.

**¿Por qué se utiliza?**
Verificar que todos los servicios de Hadoop se hayan iniciado correctamente.

**¿Para qué sirve?**
Diagnóstico y validación del estado del cluster.

**Salida esperada:**
```
NameNode
SecondaryNameNode
ResourceManager
Jps
```

**[IMAGEN: Captura de pantalla del comando jps mostrando los procesos activos]**

---

#### **Comando 4: Verificar DataNodes conectados**
```bash
hdfs dfsadmin -report
```

**¿Qué hace?**
Muestra un reporte detallado del estado del sistema de archivos distribuido (HDFS).

**¿Por qué se utiliza?**
Confirmar que los DataNodes están conectados al NameNode y reportando correctamente su capacidad.

**¿Para qué sirve?**
- Verificar la capacidad total del cluster
- Confirmar el número de DataNodes activos
- Revisar el espacio disponible y utilizado
- Validar el estado de replicación de bloques

**Información mostrada:**
- Configured Capacity: Capacidad total configurada
- DFS Remaining: Espacio disponible
- Live datanodes: Lista de DataNodes activos con sus estadísticas

**[IMAGEN: Captura de pantalla del reporte de HDFS mostrando 2 DataNodes activos y capacidad total de ~1.97 TB]**

---

### Paso 3: Crear Directorio en HDFS

#### **Comando:**
```bash
hdfs dfs -mkdir -p /data
```

**¿Qué hace?**
Crea un directorio llamado `/data` en el sistema de archivos distribuido HDFS.

**Desglose del comando:**
- `hdfs dfs`: Cliente de línea de comandos para interactuar con HDFS
- `-mkdir`: Operación para crear directorio
- `-p`: Crea directorios padres si no existen (similar a `mkdir -p` en Linux)
- `/data`: Ruta del directorio a crear

**¿Por qué se utiliza?**
HDFS requiere que los directorios de destino existan antes de subir archivos.

**¿Para qué sirve?**
- Organizar archivos en HDFS de forma jerárquica
- Separar diferentes conjuntos de datos o proyectos
- Preparar el sistema para recibir datos de entrada

**[IMAGEN: Captura de pantalla del comando hdfs dfs -mkdir -p /data]**

---

#### **Comando de verificación:**
```bash
hdfs dfs -ls /
```

**¿Qué hace?**
Lista el contenido del directorio raíz de HDFS.

**¿Por qué se utiliza?**
Confirmar que el directorio `/data` fue creado exitosamente.

**¿Para qué sirve?**
Navegar y explorar la estructura de directorios en HDFS.

**Salida esperada:**
```
drwxr-xr-x   - root supergroup          0 2025-11-23 16:01 /data
drwxr-xr-x   - root supergroup          0 2025-11-23 15:41 /input
```

**[IMAGEN: Captura de pantalla del comando hdfs dfs -ls / mostrando los directorios creados]**

---

### Paso 4: Copiar Archivo al Contenedor

#### **Comando:**
```powershell
docker cp C:\Proyectos\Hadoop\palabras_1gb.txt namenode:/root/palabras_1gb.txt
```

**¿Qué hace?**
Copia el archivo `palabras_1gb.txt` desde el sistema de archivos de Windows al sistema de archivos interno del contenedor `namenode`.

**Desglose del comando:**
- `docker cp`: Comando para copiar archivos entre host y contenedor
- `C:\Proyectos\Hadoop\palabras_1gb.txt`: Ruta origen en Windows
- `namenode:/root/palabras_1gb.txt`: Destino (contenedor:ruta)

**¿Por qué se utiliza?**
Los contenedores Docker tienen sistemas de archivos aislados. Para subir datos a HDFS, primero deben estar dentro del contenedor.

**¿Para qué sirve?**
- Transferir datos desde el host a un contenedor Docker
- Preparar archivos para su posterior carga en HDFS
- Evitar montar volúmenes adicionales para transferencias puntuales

**Tiempo estimado:** 10-30 segundos dependiendo del sistema.

**[IMAGEN: Captura de pantalla del comando docker cp mostrando "Successfully copied 1.19GB"]**

---

### Paso 5: Subir Archivo a HDFS

#### **Comando:**
```bash
hdfs dfs -put /root/palabras_1gb.txt /data/
```

**¿Qué hace?**
Carga el archivo desde el sistema de archivos local del contenedor hacia HDFS.

**Desglose del comando:**
- `hdfs dfs`: Cliente HDFS
- `-put`: Operación de carga (upload)
- `/root/palabras_1gb.txt`: Ruta origen (local en contenedor)
- `/data/`: Directorio destino en HDFS

**¿Por qué se utiliza?**
Es el método estándar para ingresar datos en el sistema de archivos distribuido de Hadoop.

**¿Para qué sirve?**
- Distribuir automáticamente el archivo en bloques de 128 MB
- Replicar cada bloque en 2 DataNodes (según configuración dfs.replication=2)
- Hacer el archivo accesible para procesamiento distribuido

**Proceso interno:**
1. El archivo se divide en bloques de 128 MB
2. NameNode decide dónde almacenar cada bloque
3. Cada bloque se replica en 2 DataNodes diferentes
4. NameNode actualiza sus metadatos con la ubicación de los bloques

**Tiempo estimado:** 1-3 minutos dependiendo del cluster.

**[IMAGEN: Captura de pantalla del comando hdfs dfs -put ejecutándose]**

---

#### **Comando de verificación:**
```bash
hdfs dfs -ls -h /data/
```

**¿Qué hace?**
Lista el contenido del directorio `/data/` en HDFS con tamaños legibles para humanos.

**Desglose del comando:**
- `-ls`: Listar contenido
- `-h`: Human-readable (muestra tamaños en KB, MB, GB)
- `/data/`: Directorio a listar

**¿Para qué sirve?**
- Confirmar que el archivo se subió correctamente
- Verificar el tamaño del archivo en HDFS
- Ver permisos y propietario del archivo

**Salida esperada:**
```
-rw-r--r--   2 root supergroup      1.1 G 2025-11-23 16:04 /data/palabras_1gb.txt
```

**Explicación de columnas:**
- `-rw-r--r--`: Permisos (lectura/escritura para owner, lectura para grupo y otros)
- `2`: Factor de replicación (2 copias de cada bloque)
- `root supergroup`: Propietario y grupo
- `1.1 G`: Tamaño del archivo
- Fecha y hora de creación
- Nombre del archivo

**[IMAGEN: Captura de pantalla del comando hdfs dfs -ls -h /data/ mostrando el archivo subido]**

---

### Paso 6: Ejecutar MapReduce WordCount

#### **Comando:**
```bash
hadoop jar $HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-*.jar wordcount /data/palabras_1gb.txt /output
```

**¿Qué hace?**
Ejecuta el trabajo MapReduce de ejemplo "WordCount" que cuenta la frecuencia de cada palabra en el archivo.

**Desglose del comando:**
- `hadoop jar`: Ejecuta una aplicación MapReduce empaquetada en JAR
- `$HADOOP_HOME/share/hadoop/mapreduce/hadoop-mapreduce-examples-*.jar`: Ruta al JAR de ejemplos de Hadoop
- `wordcount`: Clase principal a ejecutar (WordCount)
- `/data/palabras_1gb.txt`: Archivo de entrada en HDFS
- `/output`: Directorio de salida en HDFS (se crea automáticamente)

**¿Por qué se utiliza?**
- Demostrar el procesamiento distribuido de Hadoop
- Analizar grandes volúmenes de datos en paralelo
- Validar que YARN y MapReduce están funcionando correctamente

**¿Para qué sirve?**
- Procesar el archivo de 1.1 GB dividiéndolo en tareas paralelas
- Contar la frecuencia de aparición de cada palabra única
- Generar un resultado ordenado alfabéticamente

**Proceso MapReduce ejecutado:**

**Fase MAP:**
```
Entrada: "hola mundo hola hadoop"
Salida Map: (hola,1), (mundo,1), (hola,1), (hadoop,1)
```

**Fase SHUFFLE:**
```
Agrupación por clave:
  hadoop -> [1]
  hola -> [1, 1]
  mundo -> [1]
```

**Fase REDUCE:**
```
Suma de valores por clave:
  hadoop -> 1
  hola -> 2
  mundo -> 1
```

**Progreso del trabajo:**
Durante la ejecución verás información como:
- Porcentaje de mappers completados
- Porcentaje de reducers completados
- Bytes leídos/escritos
- Registros procesados

**Tiempo estimado:** 3-10 minutos dependiendo de recursos del sistema.

**[IMAGEN: Captura de pantalla del inicio de la ejecución de MapReduce]**

**[IMAGEN: Captura de pantalla del progreso de MapReduce mostrando map y reduce al 100%]**

---

### Paso 7: Verificar Resultados

#### **Comando 1: Verificar directorio de salida**
```bash
hdfs dfs -ls /output/
```

**¿Qué hace?**
Lista el contenido del directorio `/output/` donde se almacenaron los resultados del MapReduce.

**¿Para qué sirve?**
Confirmar que el trabajo se ejecutó exitosamente.

**Salida esperada:**
```
Found 2 items
-rw-r--r--   2 root supergroup          0 2025-11-23 16:11 /output/_SUCCESS
-rw-r--r--   2 root supergroup 1233676648 2025-11-23 16:11 /output/part-r-00000
```

**Archivos generados:**
- `_SUCCESS`: Archivo vacío que indica éxito del trabajo
- `part-r-00000`: Archivo con los resultados (r = reducer, 00000 = número de partición)

**[IMAGEN: Captura de pantalla del comando hdfs dfs -ls /output/]**

---

#### **Comando 2: Ver primeras líneas del resultado**
```bash
hdfs dfs -cat /output/part-r-00000 | head -20
```

**¿Qué hace?**
Muestra las primeras 20 líneas del archivo de resultados.

**Desglose del comando:**
- `hdfs dfs -cat`: Lee el contenido de un archivo en HDFS
- `/output/part-r-00000`: Archivo a leer
- `|`: Pipe (tubería) que pasa la salida al siguiente comando
- `head -20`: Muestra solo las primeras 20 líneas

**¿Para qué sirve?**
Inspeccionar una muestra de los resultados sin descargar todo el archivo.

**Formato de salida:**
```
palabra1    frecuencia1
palabra2    frecuencia2
...
```

**[IMAGEN: Captura de pantalla mostrando las primeras 20 palabras con sus frecuencias]**

---

#### **Comando 3: Contar palabras únicas**
```bash
hdfs dfs -cat /output/part-r-00000 | wc -l
```

**¿Qué hace?**
Cuenta el número total de líneas en el archivo de resultados, que equivale al número de palabras únicas encontradas.

**Desglose del comando:**
- `wc -l`: Word Count con opción -l (count lines)

**¿Para qué sirve?**
Conocer la cantidad de palabras distintas en el archivo de entrada.

**[IMAGEN: Captura de pantalla mostrando el número total de palabras únicas]**

---

#### **Comando 4: Palabras más frecuentes**
```bash
hdfs dfs -cat /output/part-r-00000 | sort -k2 -nr | head -10
```

**¿Qué hace?**
Muestra las 10 palabras con mayor frecuencia de aparición.

**Desglose del comando:**
- `sort -k2`: Ordena por la segunda columna (frecuencia)
- `-n`: Ordenamiento numérico
- `-r`: Orden reverso (de mayor a menor)
- `head -10`: Muestra las primeras 10 líneas

**¿Para qué sirve?**
Análisis de los datos: identificar las palabras más comunes en el conjunto de datos.

**[IMAGEN: Captura de pantalla mostrando el top 10 de palabras más frecuentes]**

---

### Paso 8: Verificar Distribución de Datos en el Cluster

#### **Comando:**
```bash
hdfs dfsadmin -report
```

**¿Para qué sirve en este contexto?**
- Verificar que los bloques del archivo fueron distribuidos entre los DataNodes
- Confirmar la replicación de datos
- Ver el espacio utilizado después de subir el archivo de 1.1 GB

**Métricas importantes:**
- **DFS Used**: Espacio utilizado (debería mostrar ~2.2 GB debido a replicación factor 2)
- **Num of Blocks**: Número de bloques por DataNode

**[IMAGEN: Captura de pantalla del reporte HDFS después de procesar el archivo]**

---

## 📖 Explicación Detallada de Comandos HDFS

### Comandos de Gestión de Archivos

#### `hdfs dfs -ls [ruta]`
- **Función:** Lista archivos y directorios
- **Uso:** `hdfs dfs -ls /` o `hdfs dfs -ls -h /data/`
- **Opciones:** `-h` (human-readable), `-R` (recursivo)

#### `hdfs dfs -mkdir [-p] [ruta]`
- **Función:** Crea directorios
- **Uso:** `hdfs dfs -mkdir -p /usuario/datos`
- **Opciones:** `-p` (crea directorios padres)

#### `hdfs dfs -put [origen] [destino]`
- **Función:** Copia archivos locales a HDFS
- **Uso:** `hdfs dfs -put archivo.txt /data/`
- **Alternativas:** `-copyFromLocal`, `-moveFromLocal`

#### `hdfs dfs -get [origen] [destino]`
- **Función:** Descarga archivos de HDFS a local
- **Uso:** `hdfs dfs -get /data/resultado.txt ./`
- **Alternativas:** `-copyToLocal`, `-moveToLocal`

#### `hdfs dfs -cat [archivo]`
- **Función:** Muestra contenido de archivo
- **Uso:** `hdfs dfs -cat /data/texto.txt`
- **Nota:** No recomendado para archivos grandes

#### `hdfs dfs -rm [-r] [archivo/directorio]`
- **Función:** Elimina archivos o directorios
- **Uso:** `hdfs dfs -rm /data/temporal.txt`
- **Opciones:** `-r` (recursivo para directorios)

#### `hdfs dfs -cp [origen] [destino]`
- **Función:** Copia archivos dentro de HDFS
- **Uso:** `hdfs dfs -cp /data/original.txt /backup/`

#### `hdfs dfs -mv [origen] [destino]`
- **Función:** Mueve/renombra archivos en HDFS
- **Uso:** `hdfs dfs -mv /data/old.txt /data/new.txt`

#### `hdfs dfs -du [-h] [ruta]`
- **Función:** Muestra uso de espacio
- **Uso:** `hdfs dfs -du -h /data/`
- **Opciones:** `-h` (formato legible), `-s` (resumen)

#### `hdfs dfs -tail [archivo]`
- **Función:** Muestra últimas líneas de archivo
- **Uso:** `hdfs dfs -tail /logs/aplicacion.log`

---

### Comandos de Administración

#### `hdfs dfsadmin -report`
- **Función:** Reporte completo del cluster HDFS
- **Información:** Capacidad, DataNodes, replicación, espacio

#### `hdfs dfsadmin -printTopology`
- **Función:** Muestra topología del cluster
- **Información:** Estructura de racks y nodos

#### `hdfs fsck [ruta] [-files -blocks -locations]`
- **Función:** Verificación de integridad del sistema de archivos
- **Uso:** `hdfs fsck /data -files -blocks -locations`

#### `hdfs namenode -format`
- **Función:** Formatea el NameNode (CUIDADO: Borra todo)
- **Uso:** Solo en inicialización o recuperación total

---

### Comandos de YARN

#### `yarn node -list`
- **Función:** Lista NodeManagers activos
- **Información:** Estado, memoria, CPUs disponibles

#### `yarn application -list`
- **Función:** Lista aplicaciones en ejecución
- **Información:** ApplicationID, estado, progreso

#### `yarn application -status [ApplicationID]`
- **Función:** Estado detallado de una aplicación
- **Uso:** `yarn application -status application_1234_0001`

#### `yarn logs -applicationId [ApplicationID]`
- **Función:** Ver logs de una aplicación
- **Uso:** Útil para depuración de trabajos MapReduce

---

## 📊 Próximos Pasos (Tareas del Laboratorio)

## ⚠️ Problemas Comunes y Soluciones

### Problema 1: DataNodes no se conectan al NameNode

**Síntoma:**
```bash
hdfs dfsadmin -report
# Muestra: Configured Capacity: 0 (0 B)
# No aparecen datanodes en la lista
```

**Causa:** Incompatibilidad de ClusterID entre NameNode y DataNodes. Esto ocurre cuando:
- Se formatea el NameNode después de que los DataNodes ya tienen datos
- Se reinicia el cluster sin sincronizar los ClusterIDs

**Diagnóstico:**
```bash
# Ver ClusterID del NameNode
docker exec -it namenode bash -c "cat /hadoop/dfs/name/current/VERSION"

# Ver ClusterID del DataNode
docker exec -it datanode1 bash -c "cat /hadoop/dfs/data/current/VERSION"
```

Si los ClusterIDs son diferentes (ej: `CID-a9a2bc17...` vs `CID-40578f1e...`), los datanodes no se conectarán.

**Solución:**
```bash
# 1. Detener todos los servicios
docker exec -it namenode bash -c "stop-dfs.sh ; stop-yarn.sh"

# 2. Limpiar directorios de datos de los DataNodes
docker exec -it datanode1 bash -c "rm -rf /hadoop/dfs/data/*"
docker exec -it datanode2 bash -c "rm -rf /hadoop/dfs/data/*"

# 3. Reiniciar servicios
docker exec -it namenode bash -c "start-dfs.sh ; start-yarn.sh"

# 4. Esperar 10-15 segundos y verificar
docker exec -it namenode bash -c "hdfs dfsadmin -report"
```

**Resultado esperado:** Deberías ver `Live datanodes (2)` con la capacidad total del cluster.

---

### Problema 2: Puerto 8088 (YARN Web UI) no accesible desde el navegador

**Síntoma:**
- http://localhost:9870 funciona (HDFS)
- http://localhost:8088 no funciona (YARN)

**Causa:** YARN ResourceManager está escuchando solo en `127.0.0.1:8088` (localhost interno del contenedor) en lugar de `0.0.0.0:8088` (todas las interfaces).

**Diagnóstico:**
```bash
docker exec -it namenode bash -c "netstat -tuln | grep 8088"
# Si muestra: tcp 0 0 127.0.0.1:8088 -> Problema
# Debe mostrar: tcp 0 0 0.0.0.0:8088 -> Correcto
```

**Solución:**

Agregar en `hadoop-conf/yarn-site.xml`:
```xml
<property>
    <name>yarn.resourcemanager.bind-host</name>
    <value>0.0.0.0</value>
</property>
<property>
    <name>yarn.resourcemanager.webapp.address</name>
    <value>0.0.0.0:8088</value>
</property>
```

Luego reiniciar YARN:
```bash
docker exec -it namenode bash -c "stop-yarn.sh ; start-yarn.sh"
```

---

### Problema 3: Archivo `workers` con caracteres inválidos

**Síntoma:**
```bash
Starting datanodes
: hostname contains invalid characters
: hostname contains invalid characters
```

**Causa:** El archivo `workers` tiene saltos de línea Windows (CRLF) en lugar de Unix (LF), o tiene caracteres invisibles.

**Solución:**

Desde PowerShell:
```powershell
Remove-Item "c:\Proyectos\Hadoop\hadoop-conf\workers" -Force
Set-Content -Path "c:\Proyectos\Hadoop\hadoop-conf\workers" -Value "datanode1`ndatanode2" -NoNewline -Encoding ASCII
docker compose restart
```

---

### Problema 4: Error al subir archivos a HDFS

**Síntoma:**
```bash
hdfs dfs -put test.txt /input
# Error: could only be written to 0 of the 1 minReplication nodes
```

**Causa:** Los DataNodes no están conectados o los servicios HDFS no están corriendo.

**Solución:**
```bash
# Verificar que los servicios estén activos
docker exec -it namenode bash -c "jps"
# Debe mostrar: NameNode, SecondaryNameNode, ResourceManager

docker exec -it datanode1 bash -c "jps"
# Debe mostrar: DataNode, NodeManager

# Si faltan servicios, reiniciar
docker exec -it namenode bash -c "stop-dfs.sh ; stop-yarn.sh ; start-dfs.sh ; start-yarn.sh"
```

---

### Problema 5: Cluster se detiene después de reiniciar contenedores

**Síntoma:** Después de `docker compose restart` o reiniciar el PC, los servicios de Hadoop no están activos.

**Causa:** Los servicios de Hadoop (start-dfs.sh, start-yarn.sh) no se inician automáticamente al arrancar los contenedores.

**Solución temporal:**

Cada vez que reinicies los contenedores:
```bash
docker compose up -d
docker exec -it namenode bash -c "start-dfs.sh ; start-yarn.sh"
```

**Solución permanente (opcional):**

Modificar el script de inicio en el Dockerfile para que inicie automáticamente los servicios:
```dockerfile
RUN echo '#!/bin/bash\n\
# ... código existente ...\n\
service ssh start\n\
if [ "$(hostname)" = "namenode" ]; then\n\
  start-dfs.sh\n\
  start-yarn.sh\n\
fi\n\
tail -f /dev/null\n' >/usr/local/bin/start-hadoop.sh
```

Luego reconstruir la imagen: `docker build -t hadoop-custom-image .`

---

## 🔗 Referencias

- **Apache Hadoop:** https://hadoop.apache.org/
- **Documentación HDFS:** https://hadoop.apache.org/docs/stable/hadoop-project-dist/hadoop-hdfs/HdfsDesign.html
- **Documentación YARN:** https://hadoop.apache.org/docs/stable/hadoop-yarn/hadoop-yarn-site/YARN.html
- **MapReduce Tutorial:** https://hadoop.apache.org/docs/stable/hadoop-mapreduce-client/hadoop-mapreduce-client-core/MapReduceTutorial.html

---

## 👥 Información Académica

**Universidad:** Universidad Central del Ecuador  
**Facultad:** Ingeniería y Ciencias Aplicadas  
**Carrera:** Computación  
**Materia:** Taller 1  
**Periodo:** 2025 - 2026  
**Fecha de entrega:** 25 de noviembre de 2025
