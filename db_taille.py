#!/usr/bin/env python3
"""Mesure la taille de la base Supabase et l'écrit dans db_taille.json.

Lecture seule. Lancé chaque lundi, et à la demande en modifiant
.github/demande-taille (un push sur ce fichier déclenche le workflow) :
utile quand le déclenchement manuel n'est pas disponible.
"""
import datetime as dt
import json
import sys

from supabase_exec_sql import executer, project_ref

SQL_TABLES = """
SELECT c.relname AS table,
       pg_total_relation_size(c.oid) AS octets,
       pg_size_pretty(pg_total_relation_size(c.oid)) AS taille,
       c.reltuples::bigint AS lignes_estimees
  FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE n.nspname = 'public' AND c.relkind = 'r'
 ORDER BY pg_total_relation_size(c.oid) DESC LIMIT 12
"""
SQL_TOTAL = "SELECT pg_database_size(current_database()) AS octets, pg_size_pretty(pg_database_size(current_database())) AS taille"


def main():
    ref = project_ref()
    total = executer(ref, SQL_TOTAL)[0]
    tables = executer(ref, SQL_TABLES)
    data = {"mesure_le": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "base_totale": total["taille"], "octets": total["octets"],
            "quota_mo": 500, "pct_quota": round(100 * total["octets"] / (500 * 1024 * 1024), 1),
            "tables": tables}
    hist = []
    try:
        hist = json.load(open("db_taille.json", encoding="utf-8")).get("historique", [])
    except (OSError, ValueError):
        pass
    hist.append({"t": data["mesure_le"], "taille": data["base_totale"], "octets": data["octets"]})
    data["historique"] = hist[-200:]
    json.dump(data, open("db_taille.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Base : {data['base_totale']} ({data['pct_quota']} % du quota de 500 Mo)")
    for t in tables:
        print(f"  {t['table']:28} {t['taille']:>10}  ~{t['lignes_estimees']:,} lignes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
