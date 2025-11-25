#!/bin/bash

# Configuración de Java
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64

# Configuración de Hadoop
export HADOOP_HOME=/usr/local/hadoop
export HADOOP_CONF_DIR=${HADOOP_HOME}/etc/hadoop

# Usuarios para los procesos de Hadoop
export HDFS_NAMENODE_USER=root
export HDFS_DATANODE_USER=root
export HDFS_SECONDARYNAMENODE_USER=root
export YARN_RESOURCEMANAGER_USER=root
export YARN_NODEMANAGER_USER=root

# Opciones de JVM para NameNode
export HDFS_NAMENODE_OPTS="-Xmx1024m"

# Opciones de JVM para DataNode
export HDFS_DATANODE_OPTS="-Xmx512m"

# Deshabilitar verificaciones de SSH estrictas
export HADOOP_SSH_OPTS="-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null"
