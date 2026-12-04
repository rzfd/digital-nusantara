FROM nginx:1.31.10-alpine
COPY deploy/nginx/nginx.conf /etc/nginx/nginx.conf
COPY web/ /usr/share/nginx/html/
USER 101:101
EXPOSE 8080
ENTRYPOINT ["nginx", "-g", "daemon off;"]
CMD []
