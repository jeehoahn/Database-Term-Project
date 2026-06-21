import flet as ft
import duckdb

conn = duckdb.connect("pokemon.db")

query = """
SELECT
    tr.trainer_name,
    p.species,
    p.level,
    p.image_url
FROM Trainer tr
LEFT JOIN TrainerPokemon tp ON tr.trainer_id = tp.trainer_id
LEFT JOIN Pokemon p ON tp.pokemon_id = p.pokemon_id;
"""

def main(page: ft.Page):
    page.title = "Pokemon Image Viewer"
    page.scroll = "auto"

    result = conn.execute(query).fetchall()

    rows = []

    for row in result:
        rows.append(
            ft.Row([
                ft.Text(row[0]),  # trainer
                ft.Text(row[1]),  # species
                ft.Text(str(row[2])),  # level
                ft.Image(src=row[3], width=60, height=60)  # image
            ])
        )

    page.add(ft.Text("Pokemon Image Output", size=20))
    page.add(ft.Column(rows))

ft.app(target=main)