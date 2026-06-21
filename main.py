import flet as ft
import duckdb

# DB 연결
conn = duckdb.connect("pokemon.db")

# 세대 매핑 (1~6, 8세대 / 7세대 제외)
GENERATION_MAP = {
    1: "1세대",
    2: "2세대",
    3: "3세대",
    4: "4세대",
    5: "5세대",
    6: "6세대",
    8: "8세대"
}


# -----------------------------
# 1. 체육관 관장 테이블 조회
# -----------------------------
def show_generations(page: ft.Page):
    #다른 화면에서 돌아올 때 남아있던 내용들 지우고 다시 새로 시작
    page.clean()
    #제목
    page.add(ft.Text("세대 선택", size=24, weight="bold"))

    #GENERATION MAP의 키 즉 세대마다 show_trainer_pokemon(page)으로 넘어가는 버튼 생성
    for gen in GENERATION_MAP.keys():
        page.add(
            ft.ElevatedButton(
                content=ft.Text(f"{gen}세대"),
                on_click=lambda e, g=gen: show_trainers(page, g)
            )
        )

    # Pokemon 테이블 조회, show_all_pokemons(page)로 가는 버튼 생성
    page.add(
        ft.ElevatedButton(
            content=ft.Text("Pokemon Table"),
            on_click=lambda e: show_all_pokemons(page)
        )
    )
    # TrainerPokemon 테이블 조회, show_trainer_pokemon(page)로가는 버튼 생성
    page.add(
        ft.ElevatedButton(
            content=ft.Text("관계 테이블 (Trainer-Pokemon)"),
            on_click=lambda e: show_trainer_pokemon(page)
        )
    )

    #실제로 그 내용을 갱신하기
    page.update()

# -----------------------------
# 2. 포켓몬 테이블 조회
# -----------------------------

def show_all_pokemons(page):
    page.clean()

    #포켓몬 테이블 SELECT
    data = conn.execute("SELECT * FROM Pokemon").fetchall()

    page.add(ft.Text("전체 포켓몬", size=22))

    # 뒤로가기
    page.add(
        ft.ElevatedButton(
            content=ft.Text("⬅ 뒤로가기"),
            on_click=lambda e: show_generations(page)
        )
    )

    #구분선 추가
    page.add(ft.Divider())

    #조회한 테이블대로 출력
    for p in data:
        page.add(
            ft.Row([
                ft.Text(str(p[0]), width=60),   # id
                ft.Text(p[1], width=120),       # species
                ft.Text(str(p[2]), width=60)    # level
            ])
        )

    page.update()

# -----------------------------
# 3. 트레이너-포켓몬 릴레이션 테이블 조회
# -----------------------------

def show_trainer_pokemon(page):
    page.clean()

    #조인이 아닌 정말 릴레이션 테이블 그대로 가져오기
    data = conn.execute("""
        SELECT *
        FROM TrainerPokemon
        ORDER BY trainer_id, pokemon_id
    """).fetchall()

    page.add(ft.Text("Trainer - Pokemon 관계 테이블", size=22))

    # 뒤로가기
    page.add(
        ft.ElevatedButton(
            content=ft.Text("⬅ 뒤로가기"),
            on_click=lambda e: show_generations(page)
        )
    )

    page.add(ft.Divider())

    for row in data:
        page.add(
            ft.Row([
                ft.Text(f"trainer_id: {row[0]}", width=150),
                ft.Text(f"pokemon_id: {row[1]}", width=150),
            ])
        )


    page.update()

# -----------------------------
# 1. 체육관 관장 테이블 조회
# -----------------------------
def show_trainers(page: ft.Page, generation: int):
    page.clean()

    # 각 트레이너의 아이디를 8을 기준으로 나눠서 세대 구분
    # (포켓몬이 갑자기 9명의 체육관장 트레이너를 쓰기 시작하면 생기는 구조적 부실함)
    start_id = (generation - 1) * 8 + 1
    end_id = generation * 8

    query = f"""
        SELECT * FROM Trainer
        WHERE trainer_id BETWEEN {start_id} AND {end_id}
        ORDER BY trainer_id
    """

    trainers = conn.execute(query).fetchall()

    page.add(ft.Text(f"{generation}세대 체육관 관장", size=22))

    # 뒤로가기 버튼
    page.add(
        ft.ElevatedButton(
            content="⬅ 뒤로가기",
            on_click=lambda e: show_generations(page)
        )
    )

    for t in trainers:
        trainer_id = t[0]
        trainer_name = t[1]

        #체육관 트레이너 이름만 페이지에 출력하기
        page.add(
            ft.ElevatedButton(
                content=trainer_name,
                on_click=lambda e, tid=trainer_id: show_trainer_detail(page, tid)
            )
        )

    page.update()


# -----------------------------
# 4. 관장 + 포켓몬 테이블 상세 화면
# -----------------------------
def show_trainer_detail(page: ft.Page, trainer_id: int):
    page.clean()

    trainer = conn.execute(
        "SELECT * FROM Trainer WHERE trainer_id=?",
        (trainer_id,)
    ).fetchone()

    pokemons = conn.execute("""
        SELECT p.species, p.level, p.image_url
        FROM TrainerPokemon tp
        JOIN Pokemon p ON tp.pokemon_id = p.pokemon_id
        WHERE tp.trainer_id=?
    """, (trainer_id,)).fetchall()

    page.add(ft.Text(f"관장: {trainer[1]}", size=22))
    page.add(ft.Text(f"체육관: {trainer[2]}"))

    # 뒤로가기
    page.add(
        ft.ElevatedButton(
            content="⬅ 목록으로",
            on_click=lambda e: show_trainers(page, (trainer_id - 1) // 8 + 1)
        )
    )

    page.add(ft.Divider())

    for p in pokemons:
        page.add(
            ft.Row([
                ft.Text(p[0], width=120),
                ft.Text(f"Lv.{p[1]}", width=60),
                ft.Image(src=p[2], width=60, height=60)
            ])
        )

    page.update()




# -----------------------------
# 실행
# -----------------------------
def main(page: ft.Page):
    page.title = "Pokemon Gym System"

    show_generations(page)


ft.app(target=main)