import os
import json
import subprocess

# ================= CONFIG =================

logs_folder = r"C:\Users\ngadm\OneDrive - Ningen Group\Data Platform By NINGEN - Autoreports Status"
state_file = "logs_processed.json"

zabbix_server = "10.216.44.15"
zabbix_sender = r"C:\Program Files\Zabbix Agent\zabbix_sender.exe"

ERROR_ITEM_KEY = "autoreport.error"
HOST_NAME = "Pc_ons_Autoreport"

items = [
    {"host": HOST_NAME, "key": "autoreport.njeri"},
    {"host": HOST_NAME, "key": "wc.hourly.status"},
    {"host": HOST_NAME, "key": "caf.reclamation"},
    {"host": HOST_NAME, "key": "tunicheque.intraday"},
    {"host": HOST_NAME, "key": "caf.conso"},
    {"host": HOST_NAME, "key": "tunicheque.intraday9"},
    {"host": HOST_NAME, "key": "kyc.brutes"},
    {"host": HOST_NAME, "key": "kyc.nets"}  # ✅ corrigé ici
]

log_to_key = {
    "bot_njeri": "autoreport.njeri",
    "wc_hourly": "wc.hourly.status",
    "bot_reclamation": "caf.reclamation",
    "sibtelmailj_": "tunicheque.intraday",
    "caf_conso_": "caf.conso",
    "sibtelmail_client": "tunicheque.intraday9",
    "kyc_brutes": "kyc.brutes",
    "kyc_net_agences": "kyc.nets"
}

keywords = ["erreur", "exception", "fail", "failed"]

# =========================================

def load_state():
    if os.path.exists(state_file):
        with open(state_file, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()

def save_state(state):
    with open(state_file, "w", encoding="utf-8") as f:
        json.dump(list(state), f, indent=2)

def send_to_zabbix(host, key, value):
    try:
        subprocess.run(
            [
                zabbix_sender,
                "-z", zabbix_server,
                "-s", host,
                "-k", key,
                "-o", str(value)
            ],
            check=False
        )
    except Exception as e:
        print("Erreur envoi Zabbix :", e)

# ================= MAIN =================

failure_detected = {item["key"]: False for item in items}
processed_logs = load_state()

for filename in os.listdir(logs_folder):

    if filename in processed_logs:
        continue

    if not filename.lower().endswith(".txt"):
        continue

    filepath = os.path.join(logs_folder, filename)
    print(f"Lecture : {filename}")

    key_for_log = None
    filename_lower = filename.lower()

    for prefix, key in log_to_key.items():
        if filename_lower.startswith(prefix):
            key_for_log = key
            break

    if key_for_log is None:
        key_for_log = "autoreport.njeri"

    error_lines = []

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                if any(word in line.lower() for word in keywords):
                    failure_detected[key_for_log] = True
                    error_lines.append(line.strip())

    except Exception as e:
        failure_detected[key_for_log] = True
        error_lines.append(f"Impossible de lire le log: {str(e)}")

    # Envoi statut 0 / 1
    value = 0 if failure_detected[key_for_log] else 1
    send_to_zabbix(HOST_NAME, key_for_log, value)

    if failure_detected[key_for_log] and error_lines:
        error_text = (
            f"[{key_for_log}] {filename}\n" +
            "\n".join(error_lines[:5])
        )

        error_text = error_text[:2000]  # sécurité taille
        send_to_zabbix(HOST_NAME, ERROR_ITEM_KEY, error_text)

        error_text = error_text[:2000]  # sécurité taille
        send_to_zabbix(HOST_NAME, ERROR_ITEM_KEY, error_text)

    processed_logs.add(filename)

save_state(processed_logs)