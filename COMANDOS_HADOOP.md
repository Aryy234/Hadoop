# Comandos para Administrar Hadoop

## 🚀 Iniciar el Cluster Hadoop

### Opción 1: Iniciar contenedores y servicios Hadoop

```powershell
# 1. Levantar los contenedores Docker
docker compose up -d

# 2. Ingresar al namenode
docker exec -it namenode bash

# 3. Iniciar servicios HDFS
start-dfs.sh

# 4. Iniciar servicios YARN
start-yarn.sh

# 5. Verificar servicios corriendo
jps

# 6. Verificar datanodes conectados
hdfs dfsadmin -report

# 7. Salir del contenedor
exit
```

### Opción 2: Todo en un comando (desde PowerShell)

```powershell
docker compose up -d ; Start-Sleep -Seconds 5 ; docker exec -it namenode bash -c "start-dfs.sh && start-yarn.sh && sleep 5 && jps"
```

---

## 🛑 Detener el Cluster Hadoop

### Opción 1: Detener servicios y contenedores

```powershell
# 1. Ingresar al namenode
docker exec -it namenode bash

# 2. Detener servicios YARN
stop-yarn.sh

# 3. Detener servicios HDFS
stop-dfs.sh

# 4. Salir del contenedor
exit

# 5. Detener contenedores Docker
docker compose down
```

### Opción 2: Solo detener servicios Hadoop (contenedores siguen corriendo)

```powershell
docker exec -it namenode bash -c "stop-yarn.sh && stop-dfs.sh"
```

### Opción 3: Detener todo y eliminar volúmenes (CUIDADO: Borra todos los datos)

```powershell
docker exec -it namenode bash -c "stop-yarn.sh ; stop-dfs.sh" ; docker compose down -v
```

---

## 🔄 Reiniciar el Cluster Hadoop

### Reiniciar contenedores

```powershell
docker compose restart
```

### Reiniciar servicios Hadoop

```powershell
docker exec -it namenode bash -c "stop-yarn.sh ; stop-dfs.sh ; start-dfs.sh ; start-yarn.sh"
```

---

## 🔍 Verificar Estado del Cluster

### Verificar contenedores corriendo

```powershell
docker ps
```

### Verificar procesos Java en namenode

```powershell
docker exec -it namenode bash -c "jps"
```

**Deberías ver:**
- NameNode
- SecondaryNameNode
- ResourceManager
- Jps

### Verificar procesos en datanodes

```powershell
docker exec -it datanode1 bash -c "jps"
docker exec -it datanode2 bash -c "jps"
```

**Deberías ver:**
- DataNode
- NodeManager
- Jps

### Verificar estado de HDFS

```powershell
docker exec -it namenode bash -c "hdfs dfsadmin -report"
```

### Verificar topología del cluster

```powershell
docker exec -it namenode bash -c "hdfs dfsadmin -printTopology"
```

---

## 🌐 Interfaces Web

- **HDFS NameNode UI:** http://localhost:9870
- **YARN ResourceManager UI:** http://localhost:8088

---

## 📝 Notas Importantes

1. **Siempre detener servicios antes de detener contenedores** para evitar corrupción de datos
2. **No usar `docker compose down -v`** a menos que quieras eliminar todos los datos
3. **Esperar unos segundos** después de iniciar contenedores antes de iniciar servicios Hadoop
4. **Si los datanodes no se conectan**, reiniciar todo el cluster con volúmenes limpios

---

## 🔧 Comandos de Troubleshooting

### Ver logs del namenode

```powershell
docker exec -it namenode bash -c "cat /usr/local/hadoop/logs/hadoop-root-namenode-*.log | tail -50"
```

### Ver logs de datanode

```powershell
docker exec -it datanode1 bash -c "cat /usr/local/hadoop/logs/hadoop-root-datanode-*.log | tail -50"
```

### Verificar puertos abiertos en namenode

```powershell
docker exec -it namenode bash -c "netstat -tuln | grep -E '9000|8088|9870'"
```

### Formatear HDFS (CUIDADO: Borra todos los datos)

```powershell
docker exec -it namenode bash -c "stop-dfs.sh ; stop-yarn.sh ; rm -rf /hadoop/dfs/name/* ; hdfs namenode -format -force"
```
