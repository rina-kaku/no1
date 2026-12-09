import math
from dataclasses import field

import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


# 関数電卓用のダークグレーボタンを追加
@ft.control
class ScientificButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_10
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.is_degree = True  # デフォルトは度数法 (Deg)
        self.width = 450  # 列を増やしたため横幅を拡大
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=28)

        # 現在の角度モードを表示するテキスト
        self.mode_text = ft.Text(value="Deg", color=ft.Colors.GREY_400, size=14)
        self.mode_button = ScientificButton(
            content="Rad", on_click=self.button_clicked
        )

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.mode_text, self.result],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Row(
                    controls=[
                        self.mode_button,
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="sin", on_click=self.button_clicked),
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="cos", on_click=self.button_clicked),
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="tan", on_click=self.button_clicked),
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="π", on_click=self.button_clicked),
                        DigitButton(
                            content="0", expand=2, on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )

    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")

        # Deg / Rad の切り替え
        if data in ("Deg", "Rad"):
            self.is_degree = not self.is_degree
            self.mode_text.value = "Deg" if self.is_degree else "Rad"
            self.mode_button.content = "Rad" if self.is_degree else "Deg"
            self.update()
            return

        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else:
                self.result.value = self.result.value + data

        elif data == "π":
            self.result.value = str(round(math.pi, 10))
            self.new_operand = True

        elif data in ("sin", "cos", "tan"):
            try:
                val = float(self.result.value)
                # 度数法の場合はラジアンに変換
                angle = math.radians(val) if self.is_degree else val

                if data == "sin":
                    res = math.sin(angle)
                elif data == "cos":
                    res = math.cos(angle)
                elif data == "tan":
                    # tan(90°) などの無限大になるケースの判定
                    if self.is_degree and val % 180 == 90:
                        self.result.value = "Error"
                        self.reset()
                        self.update()
                        return
                    res = math.tan(angle)

                # 浮動小数点の微小な誤差を丸める
                res = round(res, 10)
                self.result.value = str(self.format_number(res))
                self.new_operand = True
            except ValueError:
                self.result.value = "Error"
                self.reset()

        elif data in ("+", "-", "*", "/"):
            self.result.value = str(
                self.calculate(
                    self.operand1, float(self.result.value), self.operator
                )
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = 0
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data == "=":
            self.result.value = str(
                self.calculate(
                    self.operand1, float(self.result.value), self.operator
                )
            )
            self.reset()

        elif data == "%":
            self.result.value = str(self.format_number(float(self.result.value) / 100))
            self.reset()

        elif data == "+/-":
            if float(self.result.value) > 0:
                self.result.value = "-" + str(self.result.value)
            elif float(self.result.value) < 0:
                self.result.value = str(
                    self.format_number(abs(float(self.result.value)))
                )

        self.update()

    def format_number(self, num):
        if num % 1 == 0:
            return int(num)
        else:
            return num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)
        elif operator == "-":
            return self.format_number(operand1 - operand2)
        elif operator == "*":
            return self.format_number(operand1 * operand2)
        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return self.format_number(operand1 / operand2)

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ（関数電卓版）"
    calc = CalculatorApp()
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)