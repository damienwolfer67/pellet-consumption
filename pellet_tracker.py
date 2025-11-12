#!/usr/bin/env python3
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Utilise le fichier de stock par défaut ou celui spécifié par la variable d'environnement
STOCK_FILE = Path(os.environ.get('STOCK_FILE', Path(__file__).parent / "stock.json"))
SAC_WEIGHT_KG = 15  # Constante : poids fixe de 15kg par sac

def load_stock():
    """Charge les données du stock depuis le fichier JSON"""
    if not STOCK_FILE.exists():
        return {
            "total_stock_kg": 0,
            "remaining_stock_kg": 0,
            "consumptions": []
        }

    try:
        with open(STOCK_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Migration : supprimer l'ancien champ sac_weight_kg s'il existe
            if "sac_weight_kg" in data:
                del data["sac_weight_kg"]
            # Migration : supprimer weight_kg des consommations existantes
            for cons in data.get("consumptions", []):
                if "weight_kg" in cons:
                    del cons["weight_kg"]
            return data
    except (json.JSONDecodeError, IOError):
        return {
            "total_stock_kg": 0,
            "remaining_stock_kg": 0,
            "consumptions": []
        }

def save_stock(data):
    """Sauvegarde les données du stock dans le fichier JSON"""
    with open(STOCK_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def init_stock(total_kg):
    """Initialise le stock total"""
    data = load_stock()
    data["total_stock_kg"] = total_kg
    data["remaining_stock_kg"] = total_kg
    data["consumptions"] = []
    save_stock(data)
    print(f"Stock initialisé à {total_kg} kg")

def add_consumption():
    """Ajoute une consommation de sac"""
    data = load_stock()

    if data["remaining_stock_kg"] < SAC_WEIGHT_KG:
        print("Erreur: Stock insuffisant!")
        return

    now = datetime.now().isoformat()
    consumption = {
        "date": now
    }

    data["consumptions"].append(consumption)
    data["remaining_stock_kg"] -= SAC_WEIGHT_KG

    save_stock(data)
    print(f"Nouveau sac consommé ({SAC_WEIGHT_KG} kg)")
    print(f"Stock restant: {data['remaining_stock_kg']} kg")

def calculate_end_date():
    """Calcule la date estimée de fin de stock"""
    data = load_stock()

    if len(data["consumptions"]) < 2:
        print("Pas assez de données pour estimer la date de fin de stock")
        print("Il faut au moins 2 consommations pour calculer la fréquence")
        return

    # Calculer les intervalles entre consommations
    consumptions = data["consumptions"]
    intervals = []

    for i in range(1, len(consumptions)):
        prev_date = datetime.fromisoformat(consumptions[i-1]["date"])
        curr_date = datetime.fromisoformat(consumptions[i]["date"])
        interval = (curr_date - prev_date).days
        intervals.append(interval)

    if not intervals:
        print("Erreur dans le calcul des intervalles")
        return

    # Calculer la moyenne des intervalles
    avg_interval = sum(intervals) / len(intervals)

    # Calculer le nombre de sacs restants
    remaining_sacs = data["remaining_stock_kg"] / SAC_WEIGHT_KG

    # Estimer la date de fin
    last_consumption = datetime.fromisoformat(consumptions[-1]["date"])
    estimated_end = last_consumption + timedelta(days=avg_interval * remaining_sacs)

    print(f"État actuel du stock:")
    print(f"  Stock total: {data['total_stock_kg']} kg")
    print(f"  Stock restant: {data['remaining_stock_kg']} kg")
    print(f"  Nombre de sacs consommés: {len(consumptions)}")
    print(f"  Nombre de sacs restants: {remaining_sacs:.1f}")
    print(f"  Fréquence moyenne: {avg_interval:.1f} jours par sac")
    print(f"  Date estimée de fin de stock: {estimated_end.strftime('%d/%m/%Y')}")
    print(f"  Jours restants estimés: {(estimated_end - datetime.now()).days:.0f} jours")

def show_status():
    """Affiche l'état actuel du stock"""
    data = load_stock()

    print(f"État du stock:")
    print(f"  Stock total: {data['total_stock_kg']} kg")
    print(f"  Stock restant: {data['remaining_stock_kg']} kg")
    print(f"  Poids par sac: {SAC_WEIGHT_KG} kg")
    print(f"  Nombre de sacs consommés: {len(data['consumptions'])}")

    if data['consumptions']:
        print(f"\nDernières consommations:")
        for cons in data['consumptions'][-5:]:  # Affiche les 5 dernières
            date = datetime.fromisoformat(cons['date'])
            print(f"  {date.strftime('%d/%m/%Y %H:%M')} - {SAC_WEIGHT_KG} kg")

def restock(nb_sacs):
    """Ajoute un réapprovisionnement de sacs"""
    data = load_stock()

    if nb_sacs <= 0:
        print("Erreur: Le nombre de sacs doit être positif!")
        return

    total_weight_added = nb_sacs * SAC_WEIGHT_KG
    data["total_stock_kg"] += total_weight_added
    data["remaining_stock_kg"] += total_weight_added

    save_stock(data)
    print(f"Réapprovisionnement de {nb_sacs} sac(s) ajouté ({total_weight_added} kg)")
    print(f"Nouveau stock total: {data['total_stock_kg']} kg")
    print(f"Nouveau stock restant: {data['remaining_stock_kg']} kg")

def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python3 pellet_tracker.py init <kg>          - Initialise le stock total")
        print("  python3 pellet_tracker.py consume           - Ajoute une consommation de sac")
        print("  python3 pellet_tracker.py restock <nb_sacs>  - Ajoute un réapprovisionnement de sacs")
        print("  python3 pellet_tracker.py estimate          - Calcule la date de fin de stock")
        print("  python3 pellet_tracker.py status            - Affiche l'état actuel")
        return

    command = sys.argv[1]

    if command == "init":
        if len(sys.argv) != 3:
            print("Usage: python3 pellet_tracker.py init <kg>")
            return
        try:
            total_kg = float(sys.argv[2])
            init_stock(total_kg)
        except ValueError:
            print("Erreur: Veuillez entrer un nombre valide pour les kilogrammes")

    elif command == "consume":
        add_consumption()

    elif command == "restock":
        if len(sys.argv) != 3:
            print("Usage: python3 pellet_tracker.py restock <nb_sacs>")
            return
        try:
            nb_sacs = int(sys.argv[2])
            restock(nb_sacs)
        except ValueError:
            print("Erreur: Veuillez entrer un nombre entier pour le nombre de sacs")

    elif command == "estimate":
        calculate_end_date()

    elif command == "status":
        show_status()

    else:
        print(f"Commande inconnue: {command}")
        print("Utilisez 'init', 'consume', 'restock', 'estimate' ou 'status'")

if __name__ == "__main__":
    main()