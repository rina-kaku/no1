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

# 天気コードから日本語の天気名を表示するための簡易辞書
WEATHER_TEXT_MAP = {
    "100": "晴", "101": "晴時々曇", "102": "晴一時雨", "104": "晴一時雪",
    "110": "晴後時々曇", "112": "晴後一時雨", "115": "晴後一時雪",
    "200": "曇", "201": "曇時々晴", "202": "曇一時雨", "204": "曇一時雪",
    "210": "曇後時々晴", "212": "曇後一時雨", "215": "曇後一時雪",
    "300": "雨", "301": "雨時々晴", "302": "雨時々止む", "303": "雨時々雪",
    "308": "雨で暴風を伴う", "311": "雨後晴", "313": "雨後曇", "314": "雨後雪",
    "400": "雪", "401": "雪時々晴", "402": "雪時々止む", "403": "雪時々雨",
    "406": "風雪強い", "411": "雪後晴", "413": "雪後曇", "414": "雪後雨",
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

            # ★ここを data_json[0] から data_json[1]（週間予報）に変更！
            weekly = data_json[1]
            publishing_office = weekly.get("publishingOffice", "")
            report_datetime = weekly.get("reportDatetime", "")
            sub_info.value = f"週間天気予報 / 発表: {publishing_office} ({report_datetime[:16].replace('T', ' ')})"

            # timeSeries[0]: 7日分の天気コード・降水確率
            ts_weather = weekly["timeSeries"][0]
            time_defines = ts_weather["timeDefines"]
            area_weather = ts_weather["areas"][0]
            weather_codes = area_weather.get("weatherCodes", [])
            pops = area_weather.get("pops", [])

            # timeSeries[1]: 7日分の最低気温・最高気温
            ts_temp = weekly["timeSeries"][1]
            area_temp = ts_temp["areas"][0]
            temps_min = area_temp.get("tempsMin", [])
            temps_max = area_temp.get("tempsMax", [])

            # 7日分のカードを生成
            for i, time_str in enumerate(time_defines):
                code = weather_codes[i] if i < len(weather_codes) else "100"
                icon_src = get_local_icon_path(code)

                # 天気テキストと降水確率
                w_text = WEATHER_TEXT_MAP.get(str(code), f"天気コード: {code}")
                pop_val = pops[i] if i < len(pops) and pops[i] != "" else "--"
                weather_label = f"{w_text}\n降水確率: {pop_val}%"

                # 最低気温・最高気温（初日は空文字 "" のことがあるためチェック）
                t_min = temps_min[i] if i < len(temps_min) and temps_min[i] != "" else "--"
                t_max = temps_max[i] if i < len(temps_max) and temps_max[i] != "" else "--"
                temp_label = f"最低 {t_min}℃ / 最高 {t_max}℃"

                card = ft.Container(
                    width=200,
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
                                weather_label,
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