import json
import pickle
import os
import shutil

# Problem 1

def split_logs(machines):
    """
    Split each machine's log into info.log, warning.log, and error.log.

    Args:
        machines: dict mapping machine name -> log file name
    Returns:
        dict {machine: {"INFO": n, "WARNING": n, "ERROR": n}}
    """
    counts = {}
    with open("info.log", "w") as info_f, \
         open("warning.log", "w") as warning_f, \
         open("error.log", "w") as error_f:
        outputs = {"INFO": info_f, "WARNING": warning_f, "ERROR": error_f}

        for machine, log_file in machines.items():
            counts[machine] = {"INFO": 0, "WARNING": 0, "ERROR": 0}
            with open(log_file, "r") as log:
                for line in log:
                    line = line.strip()
                    if line == "":
                        continue  # ignore blank lines
                    for level, out_file in outputs.items():
                        if "[" + level + "]" in line:
                            out_file.write(machine + " | " + line + "\n")
                            counts[machine][level] += 1
                            break
    return counts


def print_report(counts, error_file="error.log"):
    """Print the security status report."""
    print("SECURITY LOG REPORT")
    print("=" * 40)

    totals = {"INFO": 0, "WARNING": 0, "ERROR": 0}
    for machine, levels in counts.items():
        info = levels["INFO"]
        warning = levels["WARNING"]
        error = levels["ERROR"]
        entries = info + warning + error

        if error >= 2:
            status = "CRITICAL"
        elif error >= 1 or warning >= 1:
            status = "NEEDS ATTENTION"
        else:
            status = "OK"

        print(f"{machine}: {entries} entries | INFO {info} | "
              f"WARNING {warning} | ERROR {error} | Status: {status}")

        totals["INFO"] += info
        totals["WARNING"] += warning
        totals["ERROR"] += error

    total_entries = totals["INFO"] + totals["WARNING"] + totals["ERROR"]
    print("-" * 40)
    print(f"Total: {total_entries} entries | INFO {totals['INFO']} | "
          f"WARNING {totals['WARNING']} | ERROR {totals['ERROR']}")

    print(f"Errors (see {error_file}):")
    with open(error_file, "r") as f:
        for line in f:
            print("  " + line.rstrip("\n"))

# Problem 2: Incident Tracker

def load_incidents(csv_file):
    """Return a list of incident dicts read from the CSV file."""
    incidents = []
    with open(csv_file, "r") as f:
        next(f, None)  # skip the header line
        for line in f:
            line = line.strip()
            if line == "":
                continue
            parts = line.split(",")
            incidents.append({
                "id": int(parts[0]),
                "machine": parts[1],
                "severity": parts[2],
                "description": parts[3],
            })
    return incidents


def save_summary(incidents, json_file):
    """Save a summary to a JSON file and return the summary dict."""
    summary = {
        "total": len(incidents),
        "by_machine": {},
        "by_severity": {},
        "high_ids": [],
    }
    for inc in incidents:
        machine = inc["machine"]
        severity = inc["severity"]
        summary["by_machine"][machine] = summary["by_machine"].get(machine, 0) + 1
        summary["by_severity"][severity] = summary["by_severity"].get(severity, 0) + 1
        if severity == "high":
            summary["high_ids"].append(inc["id"])

    with open(json_file, "w") as f:
        json.dump(summary, f, indent=2)
    return summary


def archive(incidents, folder):
    """Pickle all incidents and write one JSON file per machine into folder."""
    os.makedirs(folder, exist_ok=True)

    with open(os.path.join(folder, "incidents.pkl"), "wb") as f:
        pickle.dump(incidents, f)

    by_machine = {}
    for inc in incidents:
        by_machine.setdefault(inc["machine"], []).append(inc)

    for machine, items in by_machine.items():
        with open(os.path.join(folder, machine + ".json"), "w") as f:
            json.dump(items, f, indent=2)

    return sorted(os.listdir(folder))


def load_archive(folder):
    """Return the incident list stored in folder/incidents.pkl."""
    with open(os.path.join(folder, "incidents.pkl"), "rb") as f:
        return pickle.load(f)

# Problem 3 (Bonus): Workspace Organizer and Backup System

def organize(folder):
    """Move files into logs/, data/, pickles/, other/ by extension."""
    result = {"logs": [], "data": [], "pickles": [], "other": []}

    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            continue  # leave existing subfolders alone

        ext = os.path.splitext(name)[1].lower()
        if ext == ".log":
            target = "logs"
        elif ext in (".csv", ".json"):
            target = "data"
        elif ext == ".pkl":
            target = "pickles"
        else:
            target = "other"

        target_dir = os.path.join(folder, target)
        os.makedirs(target_dir, exist_ok=True)
        shutil.move(path, os.path.join(target_dir, name))
        result[target].append(name)

    for key in result:
        result[key].sort()
    return result


def create_backup(source_dir, backup_root, label):
    """Copy source_dir to backup_root/backup_<label>; return the new path."""
    os.makedirs(backup_root, exist_ok=True)
    backup_dir = os.path.join(backup_root, "backup_" + label)
    shutil.copytree(source_dir, backup_dir, dirs_exist_ok=True)
    return backup_dir


def verify_backup(source_dir, backup_dir):
    """Return True if every file under source_dir is in backup_dir with the same size."""
    for current, _subdirs, files in os.walk(source_dir):
        for name in files:
            src_path = os.path.join(current, name)
            rel = os.path.relpath(src_path, source_dir)
            backup_path = os.path.join(backup_dir, rel)
            if not os.path.isfile(backup_path):
                return False
            if os.path.getsize(src_path) != os.path.getsize(backup_path):
                return False
    return True


def cleanup_old_backups(backup_root, keep):
    """Delete all but the newest `keep` backups; return sorted names deleted."""
    names = sorted(
        n for n in os.listdir(backup_root)
        if os.path.isdir(os.path.join(backup_root, n))
    )
    num_to_delete = max(len(names) - keep, 0)
    deleted = names[:num_to_delete]  # oldest first, so these are the oldest

    for name in deleted:
        path = os.path.join(backup_root, name)
        print("Deleting:", path)
        shutil.rmtree(path)
    return sorted(deleted)

# Test cases

if __name__ == "__main__":
    print("===== Problem 1 =====")
    with open("server_a.log", "w") as f:
        f.write("2026-10-05 08:01:12 [INFO] User alice logged in\n")
        f.write("2026-10-05 08:03:45 [WARNING] Failed login attempt for user root\n")
        f.write("2026-10-05 08:03:59 [WARNING] Failed login attempt for user root\n")
        f.write("2026-10-05 08:04:10 [ERROR] Account root locked after repeated failures\n")
        f.write("2026-10-05 08:15:30 [INFO] Firewall rules reloaded\n")
        f.write("2026-10-05 09:02:11 [INFO] User alice logged out\n")

    with open("server_b.log", "w") as f:
        f.write("2026-10-05 08:00:05 [INFO] System boot complete\n")
        f.write("2026-10-05 08:20:41 [ERROR] Disk encryption service failed to start\n")
        f.write("2026-10-05 08:21:02 [WARNING] Unencrypted volume mounted\n")
        f.write("2026-10-05 08:45:19 [INFO] User bob logged in\n")
        f.write("2026-10-05 09:10:33 [ERROR] Unauthorized access attempt on port 22\n")
        f.write("\n")
        f.write("2026-10-05 09:30:00 [INFO] Backup completed\n")

    counts = split_logs({"server_a": "server_a.log", "server_b": "server_b.log"})
    print(counts)

    with open("warning.log", "r") as f:
        print(f.read())

    print_report(counts)

    print("\n===== Problem 2 =====")
    with open("incidents.csv", "w") as f:
        f.write("id,machine,severity,description\n")
        f.write("1,server_a,high,Account root locked\n")
        f.write("2,server_b,high,Disk encryption failed\n")
        f.write("3,server_b,low,Unencrypted volume mounted\n")
        f.write("4,server_a,medium,Repeated failed logins\n")
        f.write("5,server_b,high,Unauthorized access on port 22\n")

    incidents = load_incidents("incidents.csv")
    print(len(incidents))
    print(incidents[0])

    summary = save_summary(incidents, "summary.json")
    print(summary)

    with open("summary.json", "r") as f:
        print(json.load(f) == summary)

    print(archive(incidents, "archive"))

    with open(os.path.join("archive", "server_a.json"), "r") as f:
        print([item["id"] for item in json.load(f)])

    restored = load_archive("archive")
    print(restored == incidents)

    print("\n===== Problem 3 (Bonus) =====")
    # Start clean so the test can be re-run
    for old in ["workspace", "backups"]:
        if os.path.exists(old):
            shutil.rmtree(old)
    os.mkdir("workspace")
    for name in ["a.log", "b.log", "incidents.csv", "summary.json",
                 "incidents.pkl", "notes.txt"]:
        with open(os.path.join("workspace", name), "w") as f:
            f.write(f"Test file: {name}\n")

    print(organize("workspace"))
    print(sorted(os.listdir("workspace")))

    for label in ["2026-10-01", "2026-10-02", "2026-10-03"]:
        path = create_backup("workspace", "backups", label)
        print(os.path.basename(path), verify_backup("workspace", path))

    # Damage one backup: verification must now fail
    os.remove(os.path.join("backups", "backup_2026-10-03", "logs", "a.log"))
    print(verify_backup("workspace", os.path.join("backups", "backup_2026-10-03")))

    print(cleanup_old_backups("backups", 2))
    print(sorted(os.listdir("backups")))