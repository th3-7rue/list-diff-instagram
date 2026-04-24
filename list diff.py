import subprocess
import sys
import os
import site
import importlib
import importlib.util
from pathlib import Path


BeautifulSoup = None
BASE_DIR = Path(__file__).resolve().parent


def ensure_requirements_installed():
    global BeautifulSoup

    if importlib.util.find_spec('bs4') is None:
        req_path = Path(__file__).with_name('requirements.txt')
        if not req_path.exists():
            print("Dipendenze mancanti e requirements.txt non trovato.")
            print("Installa manualmente: pip install beautifulsoup4")
            raise

        print("Dipendenze mancanti: installazione automatica in corso...")
        try:
            subprocess.check_call([
                sys.executable,
                '-m',
                'pip',
                'install',
                '-r',
                str(req_path),
            ])
        except subprocess.CalledProcessError as exc:
            print(f"Installazione automatica fallita: {exc}")
            raise

        importlib.invalidate_caches()
        user_site = site.getusersitepackages()
        if isinstance(user_site, str) and user_site and user_site not in sys.path:
            sys.path.append(user_site)

    BeautifulSoup = importlib.import_module('bs4').BeautifulSoup


def estrai_nomi_da_html(percorso_file):
    nomi = set()
    try:
        with open(percorso_file, 'r', encoding='utf-8') as f:
            soup = BeautifulSoup(f, 'html.parser')
            
            # Instagram mette i nomi utente all'interno di tag <a> o <h2> 
            # a seconda della versione del file esportato
            links = soup.find_all('a')
            for link in links:
                username = link.get_text()
                # Pulizia: rimuoviamo l'URL se il testo è un link completo
                if "instagram.com" not in username and username.strip():
                    nomi.add(username.strip().lower())
            
            # Controllo supplementare nei titoli h2 (spesso usati nei "Seguiti")
            headers = soup.find_all('h2')
            for h in headers:
                if h.get_text().strip():
                    nomi.add(h.get_text().strip().lower())
                    
        return nomi
    except Exception as e:
        print(f"Errore nella lettura di {percorso_file}: {e}")
        return set()


def trova_file_input(nome_file):
    candidati = [
        BASE_DIR / nome_file,
        BASE_DIR / 'connections' / 'followers_and_following' / nome_file,
        Path.cwd() / nome_file,
        Path.cwd() / 'connections' / 'followers_and_following' / nome_file,
    ]
    for percorso in candidati:
        if percorso.exists():
            return percorso
    return None


def pausa_finale_se_necessaria():
    # Evita che la finestra si chiuda subito quando lo script viene lanciato con doppio click su Windows.
    if os.name == 'nt' and '--no-pause' not in sys.argv:
        try:
            input("\nPremi Invio per chiudere...")
        except EOFError:
            pass

def main():
    ensure_requirements_installed()

    percorso_seguiti = trova_file_input('following.html')
    percorso_follower = trova_file_input('followers_1.html')

    if not percorso_seguiti or not percorso_follower:
        print("File Instagram non trovati.")
        print("Assicurati di avere questi file:")
        print("- following.html")
        print("- followers_1.html")
        print("Nella cartella del progetto oppure in connections/followers_and_following")
        return

    print(f"Uso file seguiti: {percorso_seguiti}")
    print(f"Uso file follower: {percorso_follower}")

    # Caricamento dei dati dai file trovati
    seguiti = estrai_nomi_da_html(percorso_seguiti)
    follower = estrai_nomi_da_html(percorso_follower)

    # Calcolo: chi è in 'seguiti' ma NON in 'follower'
    non_ricambiati = sorted(list(seguiti - follower))

    print(f"--- ANALISI COMPLETATA ---")
    print(f"Account che segui: {len(seguiti)}")
    print(f"Account che ti seguono: {len(follower)}")
    print(f"Account che NON ti ricambiano: {len(non_ricambiati)}")
    print("-" * 26)

    if non_ricambiati:
        output_path = BASE_DIR / 'lista_non_ricambiati.txt'
        with open(output_path, 'w', encoding='utf-8') as f_out:
            for user in non_ricambiati:
                print(f"- {user}")
                f_out.write(f"{user}\n")
        print(f"\nRisultato salvato in: {output_path}")
    else:
        print("Ottime notizie! Tutti ricambiano il segui.")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Errore imprevisto: {e}")
    finally:
        pausa_finale_se_necessaria()