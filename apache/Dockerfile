# Apache HTTP Server writing classic log files (like /var/log/apache2 on Ubuntu)
# instead of stdout, so Logstash and Filebeat can tail them.
FROM httpd:2.4-alpine

RUN sed -i \
      -e '/^[[:space:]]*CustomLog /d' \
      -e '/^ErrorLog /d' \
      -e 's/^#\(LoadModule remoteip_module\)/\1/' \
      conf/httpd.conf \
 && echo 'Include conf/extra/lab7.conf' >> conf/httpd.conf \
 && mkdir -p /var/log/apache2

COPY lab7.conf conf/extra/lab7.conf
COPY htdocs/ htdocs/

RUN httpd -t
