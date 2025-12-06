# Setup i Ekzekutimit Automatik të Fetch

## Windows Task Scheduler

### Hapi 1: Krijo Task në Windows Task Scheduler

1. Hap **Task Scheduler** (kërko "Task Scheduler" në Start Menu)
2. Kliko **"Create Basic Task"** në panelin e djathtë
3. Emërtoni task-in: `Daily Product Fetch`
4. Përshkrim: `Fetch products from all stores daily`

### Hapi 2: Trigger (Kur të ekzekutohet)

1. Zgjidh **"Daily"**
2. Cakto orën (rekomanduar: 03:00 AM)
3. Përsërit çdo ditë

### Hapi 3: Action (Çfarë të bëjë)

1. Zgjidh **"Start a program"**
2. Në "Program/script": `C:\Users\FireWaLL\Desktop\python2\daily_fetch.bat`
3. Në "Start in": `C:\Users\FireWaLL\Desktop\python2`

### Hapi 4: Kondicione

- Check **"Run whether user is logged on or not"**
- Check **"Run with highest privileges"** (nëse nevojitet)

### Hapi 5: Save

Kliko **Finish** dhe jepni password nëse kërkohet.

## Manual Ekzekutim

Për të ekzekutuar manualisht, përdorni:

```bash
python manage.py fetch_all_stores --search-term "iPhone" --max-pages 3
```

Ose për produkte të tjera:

```bash
python manage.py fetch_all_stores --search-term "Laptop" --max-pages 2
```

## Commands Individuale

Ju mund të ekzekutoni edhe commands individuale:

```bash
# Vetëm Gjirafa
python manage.py fetch_gjirafa_products --search-term "iPhone"

# Vetëm Foleja
python manage.py fetch_foleja_products --search-term "iPhone"

# Vetëm Neptun
python manage.py fetch_neptun_products --search-term "iPhone"

# Vetëm Aztek
python manage.py fetch_aztek_products --search-term "iPhone"
```

## Test

Për të testuar që funksionon:

```bash
python manage.py fetch_all_stores --search-term "iPhone" --max-pages 1
```

## Shënime

- Task Scheduler do të ekzekutojë script-in çdo ditë në orën e caktuar
- Logs mund të shikohen në Task Scheduler History
- Nëse doni logs në file, hiqni komentin në fund të `daily_fetch.bat`

