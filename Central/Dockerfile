# Le service central de Moba Arena dans un conteneur : un seul programme, sans systeme autour.
#   docker build -t moba-arena-central:0.1.0 Central
# Ses reglages passent par l'environnement (CENTRAL_ECOUTE, CENTRAL_BASE_FICHIER...), voir docs/CENTRAL.md
FROM golang:1.27-alpine AS atelier
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY *.go ./
COPY sql ./sql
RUN CGO_ENABLED=0 go build -trimpath -ldflags '-s -w' -o /central .

FROM scratch
COPY --from=atelier /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY --from=atelier /central /central
USER 1000:1000
ENTRYPOINT ["/central"]
HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 CMD ["/central", "sante"]
