import flet as ft


def main(page: ft.Page):

    #Hello world
    Hello_world =  ft.Text("Hello world", size = 50)

    #カウンター表示用のオブジェクト
    counter = ft.Text("0", size=50, data=0)

    #プラスボタンが押された時の
    def increment_click_plus(e: ft.Event[ft.FloatingActionButton]):
        counter.data += 1
        counter.value = str(counter.data)

    #マイナスボタンが押された時の
    def deincrement_click(e: ft.Event[ft.FloatingActionButton]):
        counter.data -= 1
        counter.value = str(counter.data)

    #＋ボタンを描画
    page.floating_action_button = ft.FloatingActionButton(
        icon=ft.Icons.ADD, key="increment", on_click=increment_click_plus
    )

    #ーボタンを描画


    #コンテンツ描画
    page.add(
        ft.SafeArea(
            expand=True,
            content=ft.Container(
                #content=counter,
                content=ft.Column(controls=[Hello_world, counter], alignment=ft.MainAxisAlignment.CENTER),
                alignment=ft.Alignment.CENTER,
            ),
        ),
       ft.FloatingActionButton(icon=ft.Icons.REMOVE, key="decrement", on_click=deincrement_click),
    )


if __name__ == "__main__":
    ft.run(main)
