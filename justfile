# Open the architecture workspace at http://localhost:8081 (Ctrl-C to stop).
structurizr:
    docker run --rm -it -p 127.0.0.1:8081:8080 -v "{{justfile_directory()}}/architecture:/usr/local/structurizr" structurizr/structurizr local
