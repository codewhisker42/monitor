# MONITORING



### Installation des prérequis:

```sh
$ apt update && apt -y install postgresql python3-{venv,pip,dev} nginx gcc libpq-dev dnsutils jq
```

Se placer dans le répertoire monitor dans lequel se trouve les sources du projet:

```sh
$ source bin/activate
```

puis exécuter la commande suivante pour installer les dépendances:

```
$ pip3 install -r requirements.txt
```

Création du répertoire qui stockera les secrets et les scripts cron:

```sh
mkdir /etc/monitoring
chown root: /etc/monitor
chmod 750 /etc/monitor
```



**<u>Configuration de la base de donnée:</u>**

Il faut d'abord se connecter à la console depuis le compte root car sinon il demandera un mot de passe mais le compte n'en a pas encore

```sh
$ su - root
$ su - postgres
$ psql
postgres #
```

On peux lister les utilisateurs actuel:

```
postgres@vps-895e31bc:~$ psql
psql (17.6 (Debian 17.6-0+deb13u1))
Type "help" for help.

postgres=#  \l
                                                 List of databases
   Name    |  Owner   | Encoding | Locale Provider | Collate |  Ctype  | Locale | ICU Rules |   Access privileges   
-----------+----------+----------+-----------------+---------+---------+--------+-----------+-----------------------
 postgres  | postgres | UTF8     | libc            | C.UTF-8 | C.UTF-8 |        |           | 
 template0 | postgres | UTF8     | libc            | C.UTF-8 | C.UTF-8 |        |           | =c/postgres          +
           |          |          |                 |         |         |        |           | postgres=CTc/postgres
 template1 | postgres | UTF8     | libc            | C.UTF-8 | C.UTF-8 |        |           | =c/postgres          +
           |          |          |                 |         |         |        |           | postgres=CTc/postgres
(3 rows)
```

<u>Création du rôle pour la base de donnée monitor:</u>

```
CREATE ROLE <user> WITH PASSWORD '<string 37>';
```

<u>Création de la base de donnée:</u>

```
CREATE DATABASE monitor OWNER <user>;
```

<u>Création du mot de passe pour postgres:</u>

```
\password postgres
<string 37>
```

<u>Création des tables requises pour l'application:</u>

```sql
CREATE TABLE devices (
    id SERIAL PRIMARY KEY,
    hostname text NOT NULL,
    last_check timestamptz DEFAULT now(),
    status text DEFAULT 'unknown'
);

CREATE TABLE services (
    id SERIAL PRIMARY KEY,
    device_id integer NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    service_name text NOT NULL,
    port integer DEFAULT 0,
    status text,
    last_check timestamptz DEFAULT now()
);
```

### Secrets

Le fichier .private se trouvera dans /etc/monitor:

```
SQLALCHEMY_DATABASE_URI=postgresql://<user>:<password>@localhost/<dbname>
API_KEY=<api key>
TOTP_SECRET=<TOTP SECRET>
```

### Scripts

<u>Les scripts seront placés dans /etc/monitor/</u>

<u>check_dns.sh:</u>

```sh
#!/bin/bash

# dépendances : dig (dnsutils) et jq

DOMAINS=("exemple.com" "exemple1.com" "exemple2.com")
OUTPUT="/tmp/dns_status.json"

# initialise un JSON vide
echo "{}" | jq '.' > "$OUTPUT"

for domain in "${DOMAINS[@]}"; do
    # A record
    a_record=$(dig +short A "$domain" | head -n1)

    # MX record
    mx_record=$(dig +short MX "$domain" | sort -n | awk '{print $2}' | sed 's/\.$//' | head -n1)

    # TXT record
    txt_record=$(dig +short TXT "$domain" | head -n1 | sed 's/^"//;s/"$//')

    # ajoute au JSON principal
    jq --arg d "$domain" --arg a "$a_record" --arg mx "$mx_record" --arg txt "$txt_record" \
       '.[$d] = {a: $a, mx: $mx, txt: $txt}' "$OUTPUT" > tmp.json && mv tmp.json "$OUTPUT"

    # si MX a un A
    if [[ -n "$mx_record" ]]; then
        mx_a=$(dig +short A "$mx_record" | head -n1)
        jq --arg d "$domain" --arg mx "$mx_record" --arg mx_a "$mx_a" \
           '.[$d][$mx] = {a: $mx_a}' "$OUTPUT" > tmp.json && mv tmp.json "$OUTPUT"
    fi

    # exemple d'un sous-domaine spécifique (ex: git)
    git_sub="git.$domain"
    git_a=$(dig +short A "$git_sub" | head -n1)
    if [[ -n "$git_a" ]]; then
        jq --arg d "$domain" --arg sub "git" --arg git_a "$git_a" \
           '.[$d][$sub] = {a: $git_a}' "$OUTPUT" > tmp.json && mv tmp.json "$OUTPUT"
    fi
done

echo "Résultats DNS enregistrés dans $OUTPUT"
```

<u>check_icmp.py:</u>

```py
#!/usr/bin/env python3
import subprocess, re, json, time

hosts = ["142.70.23.2", "95.92.88.4"]
latencies = {}

for host in hosts:
    try:
        result = subprocess.run(
            ["ping", "-c", "1", "-W", "1", host],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        match = re.search(r"time=(\d+\.?\d*) ms", result.stdout)
        if match:
            latencies[host] = f"{float(match.group(1)):.1f} ms"
        else:
            latencies[host] = "unreachable"
    except Exception:
        latencies[host] = "error"

# écrire dans un fichier JSON
with open("/tmp/ping_status.json", "w") as f:
    json.dump({
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "latencies": latencies
    }, f)
```

Et ensuite configurer une tâche cron pour chaque service:

```
* * * * * /usr/bin/python3 /etc/monitor/check_icmp.py
0 * * * * /bin/bash /etc/monitor/check_dns.sh
```

### systemd

Mise en place du service :

```sh
[Unit]
Description=Monitor Flask app
After=network.target

[Service]
User=dweeb
Group=dweeb
WorkingDirectory=/home/dweeb/monitor
Environment="PATH=/home/dweeb/monitor/bin"
ExecStart=/home/dweeb/monitor/bin/gunicorn -w 4 -b 127.0.0.1:8000 app:app

[Install]
WantedBy=multi-user.target
```

## <u>Configuration des clients</u> 

Il faudra mettre en place le script suivant :

```sh
#!/bin/bash

function check_root() {

	if [[ "$EUID" != 0 ]]; then

		echo "[!] You must run this script as root"
		exit 1

	fi

}


function check_service() {


	if systemctl is-active --quiet "$1"; then

		return 0

	else

		return 1

	fi

}

function check_dns() {

	result=$(dig +short A monitor.rootnest.eu)
	if [[ "$result" == "148.113.204.80" ]]; then

		echo "[*] DNS OK"
		return 0

	else

		echo "[*] DNS ERROR"
		return 1

	fi

}


function show_help() {
    echo "Usage: $0 [OPTION]"
    echo
    echo "Options:"
    echo "  -a        Add a new device to monitoring"
    echo "  -u        Update the status of services for the device"
    echo "  -h        Show this help message"
    echo
    echo "Examples:"
    echo "  $0 -a"
    echo "  $0 -u"
    exit 0
}


function send_update() {
    local service=$1
    local status=$2
    local port=$3

    /usr/bin/curl -s -X POST \
        --cert /root/certs/hostname.crt \
        --key /root/certs/hostname.key \
        --cacert /root/certs/ca.crt \
        -H "X-API-Key: <api_key>" \
        -H "X-Hostname: hostname" \
        -H "X-Service: $service" \
        -H "X-Status: $status" \
        -H "X-Port: $port" \
        https://monitor.example.com/update >/dev/null

		echo "[*] $service $status"
}


check_root

if [[ $# -eq 0 ]]; then

	show_help

fi


if [[ $1 == "-a" && $# -gt 0 ]]; then

	echo "[!] Adding device on monitoring"
	/usr/bin/curl -X POST --cert /path/to/hostname.crt --key /path/to/hostname.key --cacert /path/to/ca.crt -H "X-API-Key: <api_key>" -H "X-Hostname: pve" -H "X-Status: up" https://monitor.example.com/addDevice
	send_update "sshd" "up" 22

elif [[ $1 == "-u" && $# -gt 0 ]]; then

	if ! check_dns; then

		send_update "sshd" "unknown" 22

	else

		if check_service sshd; then

			send_update "sshd" "up" 22

		else

			send_update "sshd" "down" 22

		fi

	fi

fi

```

Et ensuite créer une tache cron :

```
* * * * * /bin/bash /path/check_service.sh
```

## Sécurisation

Afin d'authentifier les clients et pas autoriser les requêtes de n'importe où, je vais mettre en place mTLS de sorte que les clients utiliseront leur clé pour s'authentifier auprès du serveur.

<u>Création des certificats pour la CA:</u>

```sh
# clé privée de la CA
openssl genrsa -out ca.key 4096

# certificat auto-signé de la CA
openssl req -x509 -new -nodes -key ca.key -sha256 -days 3650 -out ca.crt \
  -subj "/C=FR/ST=Ile-de-France/L=Paris/O=MyCompany/CN=MyRootCA"
```

<u>Création des certificats pour le serveur:</u>

```sh
# clé privée serveur
openssl genrsa -out server.key 2048

# CSR (Certificate Signing Request)
openssl req -new -key server.key -out server.csr \
  -subj "/C=FR/ST=Ile-de-France/L=Paris/O=MyCompany/CN=monitor.example.com"

# signer avec la CA
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
  -out server.crt -days 365 -sha256
```

<u>Création des certificats pour les clients:</u>

```sh
# clé privée client
openssl genrsa -out client1.key 2048

# CSR client
openssl req -new -key client1.key -out client1.csr \
  -subj "/C=FR/ST=Ile-de-France/L=Paris/O=MyCompany/CN=client1"

# signer avec la CA
openssl x509 -req -in client1.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
  -out client1.crt -days 365 -sha256
```

Et au niveau d'nginx :

```nginx
server {

	server_name monitor.example.com;
	listen 80;
	return 301 https://$host$request_uri;
}

server {

	server_name monitor.example.com;
	listen 443 ssl;
	http2 on;
	ssl_certificate /root/example.com_ecc/fullchain.cer;
	ssl_certificate_key /root/example.com_ecc/example.com.key;
	ssl_client_certificate /path/to/ca.crt;

	location / {

		proxy_pass http://127.0.0.1:8000;
		proxy_set_header Host $host;
		proxy_set_header X-Real-IP $remote_addr;
	}
}
```

