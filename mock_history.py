import sqlite3
import random
from datetime import datetime, timedelta

def mock_history():
    conn = sqlite3.connect("data/comparador.db")
    
    # Pegar todos os listings atuais e seus preços mais recentes
    listings = conn.execute("""
        SELECT l.id, p.price 
        FROM listings l
        JOIN price_snapshots p ON p.listing_id = l.id
        GROUP BY l.id
    """).fetchall()
    
    now = datetime.utcnow()
    inserted = 0
    
    for listing_id, base_price in listings:
        if base_price is None:
            continue
            
        # Vamos gerar 20 pontos de dados para os últimos 30 dias
        for i in range(1, 21):
            # Dias atrás: entre 1 e 30
            days_ago = 30 - (i * 1.5)
            past_date = now - timedelta(days=days_ago)
            
            # Flutuação de -15% a +15%
            variation = random.uniform(-0.15, 0.15)
            historical_price = round(base_price * (1 + variation), 2)
            
            # Inserir no banco
            conn.execute(
                "INSERT INTO price_snapshots (listing_id, price, currency, fetched_at) VALUES (?, ?, 'BRL', ?)",
                (listing_id, historical_price, past_date.isoformat())
            )
            inserted += 1
            
    conn.commit()
    conn.close()
    print(f"Sucesso! {inserted} pontos de histórico simulados foram inseridos.")

if __name__ == "__main__":
    mock_history()
