from bs4 import BeautifulSoup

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

def main():
    # Caricamento dei dati dai tuoi file specifici
    seguiti = estrai_nomi_da_html('following.html')
    follower = estrai_nomi_da_html('followers_1.html')

    # Calcolo: chi è in 'seguiti' ma NON in 'follower'
    non_ricambiati = sorted(list(seguiti - follower))

    print(f"--- ANALISI COMPLETATA ---")
    print(f"Account che segui: {len(seguiti)}")
    print(f"Account che ti seguono: {len(follower)}")
    print(f"Account che NON ti ricambiano: {len(non_ricambiati)}")
    print("-" * 26)

    if non_ricambiati:
        with open('lista_non_ricambiati.txt', 'w', encoding='utf-8') as f_out:
            for user in non_ricambiati:
                print(f"- {user}")
                f_out.write(f"{user}\n")
        print(f"\nRisultato salvato in 'lista_non_ricambiati.txt'")
    else:
        print("Ottime notizie! Tutti ricambiano il segui.")

if __name__ == "__main__":
    main()