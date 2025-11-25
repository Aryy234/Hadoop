FROM ubuntu:22.04

ARG HADOOP_VERSION=3.4.2
ENV HADOOP_VERSION=${HADOOP_VERSION}
ENV HADOOP_URL=https://dlcdn.apache.org/hadoop/common/hadoop-3.4.2/hadoop-3.4.2.tar.gz
ENV HADOOP_HOME=/usr/local/hadoop
ENV PATH=$PATH:$HADOOP_HOME/bin:$HADOOP_HOME/sbin
ENV JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64

RUN apt-get update && \
    apt-get install -y openjdk-11-jdk ssh rsync wget vim sudo net-tools iputils-ping && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

RUN wget $HADOOP_URL -O /tmp/hadoop.tar.gz && \
    tar -xzf /tmp/hadoop.tar.gz -C /usr/local && \
    mv /usr/local/hadoop-$HADOOP_VERSION $HADOOP_HOME && \
    rm /tmp/hadoop.tar.gz

RUN ssh-keygen -t rsa -P '' -f /root/.ssh/id_rsa && \
    cat /root/.ssh/id_rsa.pub >> /root/.ssh/authorized_keys && \
    chmod 0600 /root/.ssh/authorized_keys

ENV HDFS_NAMENODE_USER=root
ENV HDFS_DATANODE_USER=root
ENV HDFS_SECONDARYNAMENODE_USER=root
ENV YARN_RESOURCEMANAGER_USER=root
ENV YARN_NODEMANAGER_USER=root

# Copiar configuración personalizada
COPY hadoop-conf/log4j.properties $HADOOP_HOME/etc/hadoop/
# Prompt más claro
RUN echo "export PS1='[\u@\h] \$ '" >> /root/.bashrc
# Script de inicio con autoconfiguración de hosts
RUN echo '#!/bin/bash\n\
echo "Registrando hosts del cluster..."\n\
echo "127.0.0.1 $(hostname)" >> /etc/hosts\n\
for host in namenode datanode1 datanode2; do\n\
if ! grep -q $host /etc/hosts; then echo "$(getent hosts $host | awk '\''{print $1, $2}'\'')" >> /etc/hosts\n\
fi\n\
done\n\
service ssh start\n\
tail -f /dev/null\n' >/usr/local/bin/start-hadoop.sh && chmod +x /usr/local/bin/start-hadoop.sh

EXPOSE 22 9870 8088

CMD ["/usr/local/bin/start-hadoop.sh"]