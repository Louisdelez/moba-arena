#!/bin/sh
# Installe le service central de Moba Arena sur une petite machine Debian ou Ubuntu : PostgreSQL, le service, son demarrage automatique et une sauvegarde par jour.
#   sudo ./installe.sh jeu.exemple.fr        avec un nom de domaine qui mene a cette machine (certificat gratuit, renouvele tout seul)
#   sudo ./installe.sh 203.0.113.7           sans nom de domaine : fabrique un certificat a mettre dans le jeu
# Peut se relancer : il met le programme a jour et garde la base, les reglages et les certificats.
set -eu
adresse="${1:-}"
[ -n "$adresse" ] || { echo "Usage : sudo ./installe.sh nom-de-domaine-ou-adresse"; exit 1; }
[ "$(id -u)" = 0 ] || { echo "A lancer avec sudo"; exit 1; }
case "$adresse" in *[!A-Za-z0-9.:-]*) echo "Adresse invalide"; exit 1 ;; esac
ici="$(cd "$(dirname "$0")" && pwd)"
case "$(uname -m)" in
	x86_64) programme="$ici/central-linux-amd64" ;;
	aarch64) programme="$ici/central-linux-arm64" ;;
	*) echo "Machine non prevue : $(uname -m)"; exit 1 ;;
esac
[ -f "$programme" ] || { echo "Il manque $programme"; exit 1; }

echo "== PostgreSQL"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -yq postgresql ca-certificates openssl
systemctl enable --now postgresql

echo "== Le service"
id moba >/dev/null 2>&1 || useradd --system --home-dir /var/lib/moba --shell /usr/sbin/nologin moba
install -d -o moba -g moba -m 0700 /var/lib/moba /var/lib/moba/donnees
install -d -o postgres -g postgres -m 0700 /var/backups/moba
install -m 0755 "$programme" /usr/local/bin/moba-central.neuf
mv -f /usr/local/bin/moba-central.neuf /usr/local/bin/moba-central

cd /var/lib/moba
if [ ! -f central.json ]; then
	mdp="$(openssl rand -hex 24)"
	if runuser -u postgres -- psql -tAc "select 1 from pg_roles where rolname = 'moba'" | grep -q 1; then
		printf "alter role moba login password '%s';\n" "$mdp" | runuser -u postgres -- psql -q
	else
		printf "create role moba login password '%s';\n" "$mdp" | runuser -u postgres -- psql -q
	fi
	runuser -u postgres -- psql -tAc "select 1 from pg_database where datname = 'moba'" | grep -q 1 || runuser -u postgres -- createdb -O moba moba
	domaine="$adresse"; certificat=""; cle=""
	if printf %s "$adresse" | grep -Eq '^[0-9.]+$|:'; then
		runuser -u moba -- /usr/local/bin/moba-central certificat "$adresse"
		domaine=""; certificat="certificat.pem"; cle="cle.pem"
	fi
	umask 077
	cat > central.json <<FIN_REGLAGES
{
	"ecoute": ":7790",
	"relais": ":7790",
	"domaine": "$domaine",
	"certificat": "$certificat",
	"cle": "$cle",
	"base": "postgres://moba:$mdp@127.0.0.1:5432/moba",
	"niveau_draft": 1,
	"niveau_classee": 1
}
FIN_REGLAGES
	chown moba:moba central.json
fi

cat > /etc/systemd/system/moba-central.service <<'FIN_UNITE'
[Unit]
Description=Moba Arena, service central
After=network-online.target postgresql.service
Wants=network-online.target

[Service]
User=moba
WorkingDirectory=/var/lib/moba
ExecStart=/usr/local/bin/moba-central
Restart=always
RestartSec=3
TimeoutStopSec=20
AmbientCapabilities=CAP_NET_BIND_SERVICE
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
PrivateTmp=true
PrivateDevices=true
ReadWritePaths=/var/lib/moba
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
FIN_UNITE

# Une copie de la base par nuit, quatorze jours gardes
cat > /usr/local/bin/moba-sauvegarde <<'FIN_COPIE'
#!/bin/sh
set -eu
f="/var/backups/moba/moba-$(date +%F).dump"
pg_dump -Fc -f "$f.neuf" moba
mv "$f.neuf" "$f"
find /var/backups/moba -name 'moba-*.dump' -mtime +14 -delete
FIN_COPIE
chmod 0755 /usr/local/bin/moba-sauvegarde
cat > /etc/systemd/system/moba-sauvegarde.service <<'FIN_UNITE'
[Unit]
Description=Moba Arena, copie de la base

[Service]
Type=oneshot
User=postgres
ExecStart=/usr/local/bin/moba-sauvegarde
FIN_UNITE
cat > /etc/systemd/system/moba-sauvegarde.timer <<'FIN_UNITE'
[Unit]
Description=Moba Arena, copie de la base chaque nuit

[Timer]
OnCalendar=*-*-* 04:20:00
Persistent=true

[Install]
WantedBy=timers.target
FIN_UNITE

# Le pare-feu de la machine, s'il est allume. Celui de l'hebergeur s'ouvre dans son tableau de bord.
if command -v ufw >/dev/null 2>&1 && ufw status | grep -q "Status: active"; then
	ufw allow 7790/tcp; ufw allow 7790/udp; ufw allow 80/tcp
fi

systemctl daemon-reload
systemctl enable --now moba-sauvegarde.timer
systemctl enable moba-central
systemctl restart moba-central
sleep 3
systemctl --no-pager --lines 6 status moba-central || true
echo
echo "== Pour les joueurs : dans service.txt, a cote de MobaArena.exe, ecrire"
echo "   wss://$adresse:7790"
if [ -f certificat.pem ]; then
	echo "   et mettre le certificat ci-dessous dans le jeu (docs/CENTRAL.md, « Sans nom de domaine ») :"
	cat certificat.pem
fi
