import datetime
import os
import flet as ft
import requests

AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL_BASE = "https://www.jma.go.jp/bosai/forecast/data/forecast/"
LOCAL_ICON_DIR = "weather"

# 天気コードと、weatherフォルダ内の30種類のSVGファイル名の対応辞書
WEATHER_CODE_MAP = {
    # 100番台（晴ベース）
    "100": "100.svg", "101": "101.svg", "102": "102.svg", "103": "102.svg",
    "104": "104.svg", "105": "104.svg", "106": "102.svg", "107": "102.svg",
    "108": "102.svg", "110": "110.svg", "111": "110.svg", "112": "112.svg",
    "113": "112.svg", "114": "112.svg", "115": "115.svg", "116": "115.svg",
    "117": "115.svg", "118": "112.svg", "119": "112.svg", "120": "102.svg",
    "121": "102.svg", "122": "112.svg", "123": "100.svg", "124": "100.svg",
    "125": "112.svg", "126": "112.svg", "127": "112.svg", "128": "112.svg",
    "130": "100.svg", "131": "100.svg", "132": "101.svg", "140": "102.svg",
    "160": "104.svg", "170": "104.svg", "181": "115.svg",
    # 200番台（曇ベース）
    "200": "200.svg", "201": "201.svg", "202": "202.svg", "203": "202.svg",
    "204": "204.svg", "205": "204.svg", "206": "202.svg", "207": "202.svg",
    "208": "202.svg", "209": "200.svg", "210": "210.svg", "211": "210.svg",
    "212": "212.svg", "213": "212.svg", "214": "212.svg", "215": "215.svg",
    "216": "215.svg", "217": "215.svg", "218": "212.svg", "219": "212.svg",
    "220": "202.svg", "221": "202.svg", "222": "212.svg", "223": "201.svg",
    "224": "212.svg", "225": "212.svg", "226": "212.svg", "228": "215.svg",
    "229": "215.svg", "230": "215.svg", "231": "200.svg", "240": "202.svg",
    "250": "204.svg", "260": "204.svg", "270": "204.svg", "281": "215.svg",
    # 300番台（雨ベース）
    "300": "300.svg", "301": "301.svg", "302": "302.svg", "303": "303.svg",
    "304": "300.svg", "306": "300.svg", "308": "308.svg", "309": "303.svg",
    "311": "311.svg", "313": "313.svg", "314": "314.svg", "315": "314.svg",
    "316": "311.svg", "317": "313.svg", "320": "311.svg", "321": "313.svg",
    "322": "303.svg", "323": "311.svg", "324": "311.svg", "325": "311.svg",
    "326": "314.svg", "327": "314.svg", "328": "300.svg", "329": "300.svg",
    "340": "400.svg", "350": "300.svg", "361": "411.svg", "371": "413.svg",
    # 400番台（雪ベース）
    "400": "400.svg", "401": "401.svg", "402": "402.svg", "403": "403.svg",
    "405": "400.svg", "406": "406.svg", "407": "406.svg", "409": "403.svg",
    "411": "411.svg", "413": "413.svg", "414": "414.svg", "420": "411.svg",
    "421": "413.svg", "422": "414.svg", "423": "414.svg", "425": "400.svg",
    "426": "400.svg", "427": "400.svg", "450": "400.svg",
}


def get_local_icon_path(weather_code: str) -> str:
    """天気コードからローカルのSVGアイコンパス（weather/○○.svg）を返す"""
    code_str = str(weather_code)
    svg_name = WEATHER_CODE_MAP.get(code_str, f"{code_str}.svg")
    icon_path = f"{LOCAL_ICON_DIR}/{svg_name}"

    # 万が一未登録のコードが来た場合のフォールバック（100番台→100.svg 等）
    if not os.path.exists(icon_path):
        fallback_name = f"{code_str[0]}00.svg" if code_str else "100.svg"
        icon_path = f"{LOCAL_ICON_DIR}/{fallback_name}"

    return icon_path


def format_date(iso_str: str) -> str:
    """ISO形式の日時文字列を 'M/D (曜)' に変換"""
    dt = datetime.datetime.fromisoformat(iso_str)
    weekdays = ["月", "火", "水", "木", "金", "土", "日"]
    return f"{dt.month}/{dt.day} ({weekdays[dt.weekday()]})"


def main(page: ft.Page):
    page.title = "気象庁 天気予報アプリ"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window.width = 960
    page.window.height = 680
    page.padding = 0

    # 1. 地域リストJSONの取得
    try:
        area_data = requests.get(AREA_URL, timeout=10).json()
        centers = area_data.get("centers", {})
        offices = area_data.get("offices", {})
    except Exception as e:
        page.add(ft.Text(f"地域データの取得に失敗しました: {e}", color=ft.Colors.RED))
        return

    # 右側：天気表示エリアのコントロール
    header_title = ft.Text(
        "左のリストから地域を選択してください",
        size=22,
        weight=ft.FontWeight.BOLD,
    )
    sub_info = ft.Text("", size=13, color=ft.Colors.GREY_700)
    forecast_row = ft.Row(wrap=True, spacing=16, run_spacing=16)
    loading_ring = ft.ProgressRing(visible=False)

    def load_forecast(office_code: str, office_name: str):
        """選択された地域コードの天気予報JSONを取得して画面を更新"""
        header_title.value = f"{office_name}の天気予報"
        sub_info.value = "データを取得中..."
        forecast_row.controls.clear()
        loading_ring.visible = True
        page.update()

        url = f"{FORECAST_URL_BASE}{office_code}.json"
        try:
            data_json = requests.get(url, timeout=10).json()

            # 短期予報（直近2〜3日分）を抽出
            short_term = data_json[0]
            publishing_office = short_term.get("publishingOffice", "")
            report_datetime = short_term.get("reportDatetime", "")
            sub_info.value = f"発表: {publishing_office} ({report_datetime[:16].replace('T', ' ')})"

            # timeSeries[0]: 天気・天気コード
            ts_weather = short_term["timeSeries"][0]
            time_defines = ts_weather["timeDefines"]
            area_weather = ts_weather["areas"][0]
            weather_codes = area_weather.get("weatherCodes", [])
            weathers = area_weather.get("weathers", [])

            # timeSeries[2]: 気温（存在する場合に日付ごとの最低/最高を取得）
            temp_by_date = {}
            if len(short_term["timeSeries"]) > 2:
                ts_temp = short_term["timeSeries"][2]
                temp_times = ts_temp.get("timeDefines", [])
                temps = ts_temp["areas"][0].get("temps", [])
                for t_str, val in zip(temp_times, temps):
                    d_key = t_str[:10]
                    temp_by_date.setdefault(d_key, []).append(val)

            # 日ごとのカードを生成
            for i, time_str in enumerate(time_defines):
                code = weather_codes[i] if i < len(weather_codes) else "100"
                weather_text = (
                    weathers[i].replace(" ", "\n") if i < len(weathers) else ""
                )
                icon_src = get_local_icon_path(code)

                # 気温表示の組み立て
                d_key = time_str[:10]
                day_temps = temp_by_date.get(d_key, [])
                if len(day_temps) >= 2:
                    temp_label = f"最低 {day_temps[0]}℃ / 最高 {day_temps[-1]}℃"
                elif len(day_temps) == 1:
                    temp_label = f"気温 {day_temps[0]}℃"
                else:
                    temp_label = "気温データなし"

                card = ft.Container(
                    width=210,
                    padding=16,
                    border_radius=12,
                    bgcolor=ft.Colors.WHITE,
                    border=ft.Border.all(1, ft.Colors.BLUE_GREY_100),
                    shadow=ft.BoxShadow(
                        blur_radius=8,
                        color=ft.Colors.with_opacity(0.08, ft.Colors.BLACK),
                        offset=ft.Offset(0, 2),
                    ),
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                        controls=[
                            ft.Text(
                                format_date(time_str),
                                size=16,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.BLUE_900,
                            ),
                            ft.Image(
                                src=icon_src,
                                width=80,
                                height=60,
                                fit=ft.BoxFit.CONTAIN,
                            ),
                            ft.Text(
                                weather_text,
                                size=13,
                                text_align=ft.TextAlign.CENTER,
                            ),
                            ft.Divider(height=1),
                            ft.Text(
                                temp_label,
                                size=13,
                                weight=ft.FontWeight.W_600,
                                color=ft.Colors.DEEP_ORANGE_700,
                            ),
                        ],
                    ),
                )
                forecast_row.controls.append(card)

        except Exception as e:
            sub_info.value = f"天気データの取得エラー: {e}"
        finally:
            loading_ring.visible = False
            page.update()

    # 左側：地方（centers）＞ 都道府県（offices）のツリーリスト構築
    area_tiles = []
    for center_code, center_info in centers.items():
        child_tiles = []
        for office_code in center_info.get("children", []):
            if office_code in offices:
                office_name = offices[office_code]["name"]
                child_tiles.append(
                    ft.ListTile(
                        title=ft.Text(office_name, size=14),
                        subtitle=ft.Text(f"コード: {office_code}", size=11),
                        dense=True,
                        on_click=lambda e, c=office_code, n=office_name: load_forecast(c, n),
                    )
                )

        if child_tiles:
            area_tiles.append(
                ft.ExpansionTile(
                    title=ft.Text(center_info["name"], weight=ft.FontWeight.W_600),
                    controls=child_tiles,
                )
            )

    sidebar = ft.Container(
        width=260,
        bgcolor=ft.Colors.BLUE_GREY_50,
        border=ft.Border.only(right=ft.BorderSide(1, ft.Colors.BLUE_GREY_100)),
        content=ft.Column(
            spacing=0,
            controls=[
                ft.Container(
                    padding=16,
                    bgcolor=ft.Colors.INDIGO_700,
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.CLOUD, color=ft.Colors.WHITE),
                            ft.Text(
                                "地域一覧",
                                color=ft.Colors.WHITE,
                                size=16,
                                weight=ft.FontWeight.BOLD,
                            ),
                        ]
                    ),
                ),
                ft.ListView(
                    expand=True,
                    controls=area_tiles,
                ),
            ],
        ),
    )

    main_panel = ft.Container(
        expand=True,
        padding=24,
        bgcolor=ft.Colors.GREY_50,
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=12,
            controls=[
                header_title,
                sub_info,
                ft.Divider(),
                loading_ring,
                forecast_row,
            ],
        ),
    )

    page.add(
        ft.Row(
            expand=True,
            spacing=0,
            controls=[sidebar, main_panel],
        )
    )


if __name__ == "__main__":
    ft.run(main)