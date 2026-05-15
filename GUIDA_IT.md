# Guida Completa: Real-Time Data App

Guida passo-passo per eseguire l'applicazione in locale e nel cloud.

---

## Indice

1. [Download e Installazione Prerequisiti](#download-e-installazione-prerequisiti)
2. [Setup Locale (Tutto su una macchina)](#setup-locale)
3. [Migrazione al Cloud](#migrazione-al-cloud)
4. [Risoluzione Problemi](#risoluzione-problemi)

---

## Download e Installazione Prerequisiti

### 1. Docker Desktop

**Perché:** Per eseguire Kafka, Zookeeper, Spark e Backend in contenitori.

**Download:** https://www.docker.com/products/docker-desktop/

**Installazione:**
- Windows/Mac: Scarica installer e segui wizard
- Linux: `sudo apt-get install docker.io docker-compose`
- Dopo installazione, avvia Docker Desktop

**Verifica:** Apri terminale/PowerShell e digita:
```bash
docker --version
docker-compose --version
```

**Configurazione Docker (Windows/Mac):**
- Apri Docker Desktop settings
- Vai su "Resources"
- Assegna almeno:
  - Memory: 6 GB
  - CPUs: 4
- Applica e riavvia

---

### 2. Flutter SDK

**Perché:** Per compilare e eseguire l'app mobile.

**Download:** https://flutter.dev/docs/get-started/install

**Installazione:**

#### Windows
1. Scarica Flutter SDK zip
2. Estrai in `C:\src\flutter` (o altra cartella)
3. Aggiungi al PATH:
   - Pannello di controllo → Sistema → Impostazioni avanzate → Variabili d'ambiente
   - In "Path" utente, aggiungi: `C:\src\flutter\bin`
4. Apri nuovo PowerShell e digita:
```bash
flutter doctor
```

#### macOS
```bash
cd ~
curl -O https://storage.googleapis.com/flutter_infra_release/releases/stable/macos/flutter_macos_3.19.0-stable.zip
unzip flutter_macos_3.19.0-stable.zip
export PATH="$PATH:`pwd`/flutter/bin"
flutter doctor
```

**Verifica:** `flutter doctor` dovrebbe mostrare:
- [✓] Flutter (Channel stable, 3.19.0)
- [✓] Android toolchain - (se hai Android Studio)
- [✓] VS Code (opzionale)

---

### 3. Android Studio (per emulatore Android)

**Perché:** Per testare l'app su emulatore Android senza dispositivo fisso.

**Download:** https://developer.android.com/studio

**Installazione:**
- Scarica e installa
- Apri Android Studio → "More Actions" → "AVD Manager"
- Crea nuovo Virtual Device (es. Pixel 6, API 34)
- Scarica system image (consigliato: x86_64)
- Crea AVD

**Verifica:**
- AVD Manager → Play (▶) su device per avviare emulatore

**Nota:** Se hai un dispositivo Android fisico, puoi abilitare USB debugging (Opzioni sviluppatore) e collegarlo via USB.

---

### 4. Python 3.11+

**Perché:** Per eseguire FastAPI backend e Spark processor.

**Download:** https://www.python.org/downloads/

**Installazione:**
- Windows/macOS: Scarica installer Python 3.11+
  **IMPORTANTE:** Spunta "Add Python to PATH" durante installazione
- Linux: `sudo apt-get install python3.11 python3-pip`

**Verifica:**
```bash
python --version
pip --version
```

---

### 5. Java 11+ (OpenJDK)

**Perché:** Spark richiede Java.

**Download:** https://adoptium.net/temurin/releases/

**Installazione:**
- Windows/macOS: Scarica installer MSI/DMG per Java 11 (LTS) o Java 17
- Linux: `sudo apt-get install openjdk-11-jdk`

**Verifica:**
```bash
java -version
```
Dovresti vedere `openjdk version "11.x.x"` o superiore.

**Configurazione JAVA_HOME (se necessario):**
- Windows:
  - Variabili d'ambiente → Nuova variabile:
    - Nome: `JAVA_HOME`
    - Valore: `C:\Program Files\Eclipse Adoptium\jdk-11.0.xx+xx` (adjust path)
  - Aggiungi `%JAVA_HOME%\bin` al PATH
- macOS/Linux:
  ```bash
  export JAVA_HOME=$(/usr/libexec/java_home -v 11)
  export PATH=$JAVA_HOME/bin:$PATH
  ```

---

## Setup Locale

Ora che hai tutto installato, eseguiamo l'applicazione in locale.

### Panoramica Architettura Locale

```
Flutter App (localhost) → FastAPI (localhost:8000) → Kafka (localhost:9092) → Spark (Docker)
```

### Passo 1: Clona o crea la struttura del progetto

Se hai già i file (come generato), salta questo passo.

Altrimenti, crea la struttura:

```bash
mkdir myapp
cd myapp
# Crea le cartelle
mkdir flutter_app backend spark_processor kafka_config docker docs
```

E copia i file dalle rispettive cartelle generate.

---

### Passo 2: Avvia l'infrastruttura Docker (Kafka + Spark + Backend)

```bash
cd docker
cp .env.example .env
docker-compose up -d
```

**Cosa fa:**
- Zookeeper (porta 2181)
- Kafka (porta 9092)
- Spark Master (porta 8080) + Worker
- FastAPI Backend (porta 8000)

**Verifica:**
```bash
docker-compose ps
```

Dovresti vedere tutti i servizi "Up" e "healthy".

**Attendi 30-60 secondi** per che Kafka sia pronto.

---

### Passo 3: Crea i topic Kafka

```bash
cd kafka_config
pip install -r requirements.txt
python create_topics.py
```

**Output atteso:**
```
Topic 'events' created successfully
Topic 'aggregated' created successfully
```

Se vedi "Topic already exists", va bene uguale.

---

### Passo 4: Verifica che il backend funzioni

```bash
# Controlla health endpoint
curl http://localhost:8000/health
```

**Output atteso:**
```json
{"status":"healthy","timestamp":"2025-05-15T..."}
```

Oppure apri browser: http://localhost:8000/docs per vedere Swagger UI.

---

### Passo 5: Avvia lo Spark Processor

**Opzione A: In Docker (consigliato per local)**

```bash
# Assicurati che spark-worker sia in esecuzione
docker-compose ps spark-worker

# Copia processor.py nel container
docker cp ../spark_processor/processor.py spark:/spark-apps/

# Esegui spark-submit
docker-compose exec spark spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
  /spark-apps/processor.py
```

**Opzione B: In locale con PySpark installato**

```bash
cd spark_processor
pip install -r requirements.txt
python processor.py
```

**Output atteso:**
```
Spark streaming job started. Waiting for data...
```

Lascia questo terminale aperto (Spark è in esecuzione).

---

### Passo 6: Avvia l'app Flutter

Apri un nuovo terminale:

```bash
cd flutter_app
flutter pub get
flutter run
```

**Cosa succede:**
- Flutter compila l'app
- Se hai emulatore Android in esecuzione, si avvia lì
- Altrimenti, se hai dispositivo fisico collegato, si avvia sul dispositivo
- Oppure, se hai iOS simulator (macOS), si avvia lì

**Configurazione:**
L'app è configurata per default su `http://localhost:8000`. Va bene per locale.

---

### Passo 7: Testa il flusso completo

1. **Apri l'app Flutter** sul dispositivo/emulatore
2. Dovresti vedere il grafico (inizialmente vuoto) e la scritta "Waiting for data..."
3. **Genera eventi:** L'app non ha un pulsante per inviare eventi, quindi usa curl o Postman:

```bash
# Invia qualche evento
curl -X POST http://localhost:8000/event \
  -H "Content-Type: application/json" \
  -d '{"event_type":"sensor_reading","value":42.5,"device_id":"device_001"}'

curl -X POST http://localhost:8000/event \
  -H "Content-Type: application/json" \
  -d '{"event_type":"sensor_reading","value":43.2,"device_id":"device_001"}'

curl -X POST http://localhost:8000/event \
  -H "Content-Type: application/json" \
  -d '{"event_type":"sensor_reading","value":41.8,"device_id":"device_001"}'
```

4. **Osserva:**
   - Spark riceve eventi e ogni 30 secondi produce aggregazioni
   - Backend consuma aggregazioni e le invia via WebSocket
   - Flutter riceve e mostra il grafico in tempo reale

5. **Vedi dati storici:** Nell'app, premi il pulsante floating (bar chart) per vedere la schermata Dettagli con le ultime 100 aggregazioni.

---

### Passo 8: Verifica tutto funzioni

**Checklist:**
- [ ] Docker containers running: `docker-compose ps`
- [ ] Kafka topics created: `docker exec kafka kafka-topics --bootstrap-server localhost:9092 --list`
- [ ] Backend health: `curl http://localhost:8000/health` → `{"status":"healthy"}`
- [ ] Backend Swagger UI: http://localhost:8000/docs (dovresti vedere API docs)
- [ ] Spark UI: http://localhost:8080 (dovresti vedere Spark Master UI)
- [ ] Flutter app avviata e mostra grafico dopo 30 secondi
- [ ] Invio eventi via POST funziona
- [ ] WebSocket connesso (log in Flutter debug)

---

## Migrazione al Cloud

Ora spostiamo i servizi sul cloud usando i servizi gratuiti (Free Tier).

### Architettura Cloud

```
Flutter App → AWS EC2 (Backend) → Confluent Cloud (Kafka) → Databricks (Spark)
```

---

### Fase 1: Kafka su Confluent Cloud

#### 1.1 Crea account Confluent Cloud

1. Vai a https://confluent.cloud/
2. Sign up (puoi usare Google/GitHub)
3. Scegli "Start Free" (Free Tier)
4. Seleziona region più vicina (es. Europe - Frankfurt)
5. Crea cluster Basic (single zone)

**Attendi 2-3 minuti** per il provisioning.

#### 1.2 Ottieni credenziali

1. Nel cluster, vai su **Cluster settings**
2. Copia **Bootstrap servers** (es. `abc123.confluent.cloud:9092`)
3. Vai su **API credentials**
4. Clicca **Add key**
5. Copia **API key** e **API secret**

**IMPORTANTE:** Salva queste informazioni in un file sicuro. Non le condividere.

#### 1.3 Crea topic in Confluent Cloud

```bash
cd kafka_config
# Modifica .env con le tue credenziali Confluent
nano .env
```

Inserisci:
```
KAFKA_BROKER=<tuo-bootstrap-servers>
KAFKA_SECURITY_PROTOCOL=SASL_SSL
KAFKA_USERNAME=<tuo-api-key>
KAFKA_PASSWORD=<tuo-api-secret>
KAFKA_TOPIC_EVENTS=events
KAFKA_TOPIC_AGGREGATED=aggregated
```

Salva ed esci.

Installa requirements e crea topics:
```bash
pip install -r requirements.txt
python create_topics.py
```

**Output atteso:**
```
Topic 'events' created successfully
Topic 'aggregated' created successfully
```

Verifica in Confluent Cloud UI → Topics: dovresti vedere `events` e `aggregated`.

---

### Fase 2: Backend su AWS EC2

#### 2.1 Crea account AWS (se non l'hai)

1. Vai a https://aws.amazon.com/
2. Crea account (richiede carta di credito, ma Free Tier non addebita se rimani nei limiti)
3. Attiva Free Tier (12 mesi)

#### 2.2 Launch EC2 instance

1. Vai a AWS Console → EC2
2. Clicca **Launch instance**
3. Configura:
   - **Name:** `realtime-backend`
   - **AMI:** Amazon Linux 2023 AMI (Free Tier eligible)
   - **Instance type:** t2.micro (Free Tier)
   - **Key pair:** Crea nuova (es. `realtime-key.pem`) → Scarica
   - **Security group:**
     - Allow SSH (port 22) from your IP only
     - Allow Custom TCP (port 8000) from anywhere (o limita al tuo IP)
4. Clicca **Launch instance**

**Attendi 2 minuti** per che l'istanza sia in "running".

#### 2.3 Ottieni IP pubblico

In EC2 Dashboard → Instances → clicca sulla tua istanza → copia **Public IPv4 address** (es. `54.123.45.67`).

#### 2.4 Connettiti via SSH

**Windows (PowerShell):**
```powershell
# Cambia percorso dove hai salvato il .pem
icacls "C:\path\to\realtime-key.pem" /inheritance:r
icacls "C:\path\to\realtime-key.pem" /grant:r "$($env:USERNAME):(R)"
ssh -i "C:\path\to\realtime-key.pem" ec2-user@<tuo-ip-pubblico>
```

**macOS/Linux:**
```bash
chmod 400 realtime-key.pem
ssh -i realtime-key.pem ec2-user@<tuo-ip-pubblico>
```

Sei ora dentro l'istanza EC2.

#### 2.5 Installa Docker su EC2

```bash
# Aggiorna
sudo yum update -y

# Installa Docker
sudo yum install docker -y

# Avvia Docker
sudo service docker start

# Aggiungi utente ec2-user al gruppo docker (per evitare sudo)
sudo usermod -a -G docker ec2-user

# Esci e rientra per applicare gruppo
exit
ssh -i realtime-key.pem ec2-user@<tuo-ip-pubblico>
```

#### 2.6 Build e push Docker image (dal tuo computer locale)

**IMPORTANTE:** Questi comandi vanno eseguiti sul tuo computer locale, NON su EC2.

```bash
# Nel progetto, vai nella cartella backend
cd backend

# Builda l'immagine Docker (sostituisci yourusername con tuo Docker Hub username)
docker build -t yourusername/realtime-backend:latest .

# Login a Docker Hub
docker login

# Push l'immagine
docker push yourusername/realtime-backend:latest
```

Se non hai Docker Hub account, creane uno gratis su https://hub.docker.com/.

#### 2.7 Pull e run su EC2

Torna nella sessione SSH EC2:

```bash
# Pull l'immagine
docker pull yourusername/realtime-backend:latest

# Crea file .env con credenziali Confluent
nano .env
```

Incolla:
```
KAFKA_BROKER=<tuo-bootstrap-servers-confluent>
KAFKA_SECURITY_PROTOCOL=SASL_SSL
KAFKA_USERNAME=<tuo-api-key>
KAFKA_PASSWORD=<tuo-api-secret>
KAFKA_TOPIC_EVENTS=events
KAFKA_TOPIC_AGGREGATED=aggregated
KAFKA_CONSUMER_GROUP=backend-aggregated-consumer
```

Salva (Ctrl+X, Y, Enter).

```bash
# Run container
docker run -d \
  --name backend \
  --env-file .env \
  -p 8000:8000 \
  yourusername/realtime-backend:latest
```

**Verifica:**
```bash
docker ps
docker logs backend
```

Dovresti vedere log che mostrano backend avviato.

**Testa:**
```bash
curl http://<tuo-ip-pubblico-ec2>:8000/health
```

Dovresti ricevere JSON con status healthy.

---

### Fase 3: Spark su Databricks Community Edition

#### 3.1 Registrati a Databricks Community

1. Vai a https://community.cloud.databricks.com/
2. Sign up (puoi usare Google)
3. Attendi provisioning (pochi minuti)

#### 3.2 Prepara il notebook

1. Nel tuo progetto, apri `spark_processor/processor.py`
2. In Databricks:
   - Clicca **New Notebook**
   - Nome: `RealtimeProcessor`
   - Language: Python
   - Crea

3. Copia tutto il contenuto di `processor.py` nel notebook

4. **Modifica il notebook:**
   - Cancella le ultime 2 righe:
     ```python
     if __name__ == "__main__":
         query.awaitTermination()
     ```
   - Sostituisci con:
     ```python
     display(query)
     ```
   - Questo mostra output in Databricks invece di bloccare

#### 3.3 Crea cluster

1. Vai su **Compute** (sinistra)
2. Clicca **Create Cluster**
3. Configura:
   - **Cluster name:** `realtime-cluster`
   - **Databricks Runtime Version:** 13.3 LTS (o superiore)
   - **Node type:** `i3.xlarge` (o `i3.2xlarge` se disponibile)
   - **Enable autoscaling:** Sì (min 1, max 2)
4. Clicca **Create Cluster**
5. Attendi che cluster sia in "Running" (5-10 minuti)

#### 3.4 Configura variabili d'ambiente cluster

1. Nel cluster, clicca **Configuration**
2. In **Spark Config**, aggiungi:
   ```
   spark.sql.streaming.checkpointLocation /tmp/spark_checkpoint
   ```
3. In **Environment Variables**, aggiungi:
   ```
   KAFKA_BROKER=<tuo-bootstrap-confluent>
   KAFKA_SECURITY_PROTOCOL=SASL_SSL
   KAFKA_USERNAME=<tuo-api-key-confluent>
   KAFKA_PASSWORD=<tuo-api-secret-confluent>
   KAFKA_TOPIC_EVENTS=events
   KAFKA_TOPIC_AGGREGATED=aggregated
   ```
4. Clicca **Confirm** e **Restart** cluster

#### 3.5 Attacca notebook e esegui

1. Torna al notebook `RealtimeProcessor`
2. In alto, selettore cluster → seleziona `realtime-cluster`
3. Clicca **Run All** (o Ctrl+Enter su ogni cella)

**Output atteso:**
- La cella con `display(query)` mostra una tabella in tempo reale con aggregazioni
- Vedi righe che appaiono ogni 30 secondi

**Monitor:**
- In alto a destra, clicca su Spark UI per vedere job details
- Vedi input rate, processing time, ecc.

---

### Fase 4: Aggiorna Flutter per usare backend cloud

#### 4.1 Modifica configurazione Flutter

Nel progetto, apri `flutter_app/lib/config/app_config.dart`:

Cambia:
```dart
static const String _prodBackendUrl = 'http://<YOUR_EC2_PUBLIC_IP>:8000';
```

Inserisci l'IP pubblico della tua EC2:
```dart
static const String _prodBackendUrl = 'http://54.123.45.67:8000';
```

E cambia la riga:
```dart
String _backendUrl = _devBackendUrl;
```

In:
```dart
String _backendUrl = _prodBackendUrl;
```

**OPPURE** (più semplice): usa la schermata Settings nell'app per cambiare URL senza ricompilare.

#### 4.2 Build APK per release

```bash
cd flutter_app
flutter build apk --release
```

**Output:**
```
APK at build/app/outputs/flutter-apk/app-release.apk
```

#### 4.3 Distribuisci APK

- Copia APK sul telefono Android
- Oppure condividi via email/cloud
- Installa (devi abilitare "Install from unknown sources" in Impostazioni → Sicurezza)

**Nota:** Per distribuire su Google Play Store, segui https://flutter.dev/docs/deployment/android.

---

### Fase 5: Testa il flusso completo in cloud

1. **Apri l'app Flutter** sul telefono (APK installato)
2. Dovrebbe connettersi automaticamente a EC2 backend
3. Vedi grafico vuoto inizialmente
4. **Invia eventi:**
   ```bash
   curl -X POST http://<tuo-ip-ec2>:8000/event \
     -H "Content-Type: application/json" \
     -d '{"event_type":"sensor_reading","value":42.5,"device_id":"phone_001"}'
   ```
   (Ripeti più volte)
5. **Aspetta 30 secondi:** Spark elabora finestra
6. **Vedi grafico** che si aggiorna con valori aggregati
7. **Controlla Databricks:** notebook mostra aggregazioni in tempo reale
8. **Controlla Confluent Cloud:** Topics → `aggregated` mostra messaggi

**Flusso completo:**
```
Telefono (Flutter) → EC2 Backend → Confluent Kafka → Databricks Spark → Confluent Kafka → EC2 Backend → Telefono (WebSocket)
```

---

## Risoluzione Problemi

### Docker

**Problema:** `docker-compose up` fallisce, "port already in use"

**Soluzione:**
```bash
# Trova processo che usa la porta
netstat -ano | findstr :9092  # (Windows)
lsof -i :9092  # (macOS/Linux)

# Ferma il processo o cambia porta in docker-compose.yml
```

**Problema:** Container non partono, "permission denied"

**Soluzione:** Docker Desktop non avviato. Avvia Docker Desktop e riprova.

**Problema:** `docker-compose logs` mostra errori Kafka

**Soluzione:** Aspetta 60 secondi e riprova. Kafka ha bisogno di tempo per inizializzare.

---

### Flutter

**Problema:** `flutter doctor` mostra "Android toolchain - Android SDK not found"

**Soluzione:** Installa Android Studio, poi in Android Studio → SDK Manager → installa Android SDK.

**Problema:** Emulatore non avvia, "HAXM not installed"

**Soluzione:** Abilita virtualization in BIOS (Intel VT-x o AMD-V). Poi installa HAXM da Android SDK Manager.

**Problema:** App non si connette a backend, "Connection refused"

**Soluzione:**
- Verifica backend in esecuzione: `curl http://localhost:8000/health`
- Controlla IP in `app_config.dart`
- Se usi emulatore, `localhost` si riferisce all'emulatore stesso, non al host. Usa `10.0.2.2` per Android emulatore per raggiungere host locale. Modifica config:
  ```dart
  static const String _devBackendUrl = 'http://10.0.2.2:8000';
  ```

---

### Backend

**Problema:** `python main.py` dà errore "ModuleNotFoundError: No module named 'fastapi'"

**Soluzione:**
```bash
pip install -r requirements.txt
```

**Problema:** Backend non si connette a Kafka, "NoBrokersAvailable"

**Soluzione:**
- Verifica Kafka in esecuzione: `docker-compose ps kafka`
- Controlla `KAFKA_BROKER` in `.env`: per Docker locale deve essere `localhost:9092`
- Testa con: `telnet localhost 9092` (se telnet non installato, usa `Test-NetConnection localhost -Port 9092` su PowerShell)

**Problema:** WebSocket non funziona, Flutter mostra errore

**Soluzione:**
- Verifica CORS: `main.py` ha `allow_origins=["*"]` (va bene per dev)
- Controlla URL WebSocket in Flutter: `ws://localhost:8000/ws` (o `ws://10.0.2.2:8000/ws` per emulatore)
- Controlla che backend sia in ascolto su 0.0.0.0 (non 127.0.0.1)

---

### Spark

**Problema:** Spark job fallisce con "ClassNotFoundException: org.apache.kafka.common.serialization.StringDeserializer"

**Soluzione:** Manca il package Kafka connector. Assicurati di usare:
```bash
spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
  /spark-apps/processor.py
```

**Problema:** "Checkpoint directory does not exist"

**Soluzione:** Crea directory:
```bash
mkdir -p /tmp/spark_checkpoint
chmod 777 /tmp/spark_checkpoint
```

**Problema:** Nessun dato in output, Spark UI mostra "0 records"

**Soluzione:**
- Verifica eventi in topic Kafka: `docker exec kafka kafka-console-consumer --bootstrap-server localhost:9092 --topic events --from-beginning`
- Invia eventi manualmente via POST se non ne arrivano
- Controlla che Spark abbia lettura startingOffsets="latest" (ignora dati vecchi)

**Problema:** Databricks notebook si blocca su "Initializing"

**Soluzione:**
- Cluster non in Running? Attendi 5-10 minuti per startup
- Verifica variabili d'ambiente cluster configurate
- Controlla Spark UI per errori in stderr

---

### Confluent Cloud

**Problema:** "Authentication failed" da backend o Spark

**Soluzione:**
- Verifica API key e secret corretti
- API key deve avere ACL per read/write sui topic
- In Confluent Cloud → API credentials → clona la key e usa quella

**Problema:** "Topic authorization failed"

**Soluzione:**
- In Confluent Cloud → Cluster → Access control
- Aggiungi ACL per la API key:
  - Principal: tua API key
  - Resource Type: Topic
  - Resource Name: `events` e `aggregated`
  - Operations: Read, Write, Create

**Problema:** Connessione lenta o timeout

**Soluzione:**
- Verifica regione cluster: scegli region vicina a te
- EC2 deve essere nella stessa region per latenza minima
- Controlla security groups: Confluent Cloud richiede outbound HTTPS (443)

---

### AWS EC2

**Problema:** `ssh` connection refused o timeout

**Soluzione:**
- Verifica security group EC2: inbound SSH (22) dal tuo IP
- Verifica IP pubblico corretto
- EC2 è in "running" state?

**Problema:** Container Docker non parte, "port already allocated"

**Soluzione:**
```bash
# EC2, controlla se altro processo usa 8000
sudo netstat -tulpn | grep :8000
# Ferma processo o usa porta diversa
```

**Problema:** Backend risponde lento o timeout

**Soluzione:**
- EC2 t2.micro ha CPU limitata (1 vCPU). Può essere lento sotto carico
- Controlla CloudWatch metrics per CPU utilization
- Considera upgrade a t3.small (a pagamento, ma economico)
- Verifica che Confluent Cloud sia raggiungibile: `telnet <bootstrap> 9092`

---

### Flutter (dopo cloud)

**Problema:** App non si connette a EC2, "SocketException: Connection refused"

**Soluzione:**
- Verifica EC2 security group: inbound port 8000 aperta (almeno dal tuo IP)
- Verifica EC2 public IP corretto in `app_config.dart`
- Verifica container Docker in esecuzione: `docker ps` su EC2
- Testa da browser: http://<ec2-ip>:8000/health

**Problema:** WebSocket non connette

**Soluzione:**
- Usa `ws://<ec2-ip>:8000/ws` (non https)
- Verifica backend ha `await websocket.accept()` (ha)
- Controlla EC2 security group: porta 8000 aperta per WebSocket (stessa HTTP)

---

## Checklist Finale

### Locale
- [ ] Docker Desktop installato e running
- [ ] Flutter SDK installato e `flutter doctor` OK
- [ ] Android Studio + emulatore configurato (o dispositivo fisico)
- [ ] Python 3.11+ installato
- [ ] Java 11+ installato
- [ ] `docker-compose up -d` completato con successo
- [ ] Topic Kafka creati
- [ ] Backend risponde a /health
- [ ] Spark processor in esecuzione
- [ ] Flutter app avviata
- [ ] Eventi inviati e grafico si aggiorna

### Cloud
- [ ] Account Confluent Cloud creato, cluster running
- [ ] Topic `events` e `aggregated` creati
- [ ] Account AWS creato, EC2 t2.micro avviata
- [ ] Docker installato su EC2
- [ ] Backend Docker image buildata e pushata
- [ ] Backend container in esecuzione su EC2
- [ ] Backend risponde su `http://<ec2-ip>:8000/health`
- [ ] Account Databricks Community creato
- [ ] Cluster Databricks in Running
- [ ] Notebook Spark configurato e in esecuzione
- [ ] Flutter config aggiornato con EC2 IP
- [ ] APK buildata e installata su telefono
- [ ] App si connette a backend cloud
- [ ] Eventi inviati, Spark elabora, grafico si aggiorna

---

## Risorse Utili

- **Flutter docs:** https://flutter.dev/docs
- **FastAPI docs:** https://fastapi.tiangolo.com/
- **Kafka docs:** https://kafka.apache.org/documentation/
- **Spark Structured Streaming:** https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html
- **Confluent Cloud tutorials:** https://www.confluent.io/learn/
- **Databricks docs:** https://docs.databricks.com/

---

## Note importanti

- **Free Tier limits:**
  - Confluent Cloud: 10 GB storage, 1 cluster, limited throughput
  - AWS EC2 t2.micro: 750 ore/mese gratis per 12 mesi
  - Databricks Community: 15 GB storage, cluster si ferma dopo 2 ore idle
- **Non commettere .env** nel git! Sono gitignorati.
- **Per production reale:** aggiungi autenticazione JWT, HTTPS, database persistente, monitoring.
- **Costi:** Se superi Free Tier, AWS e Confluent addebitano. Monitora usage.

---

Buon lavoro! 🚀
