# -*- coding: utf-8 -*-
"""Задание 4-13-5. Максимум из N введённых чисел."""

n = int(input("Введите количество чисел N: "))

if n <= 0:
    print("Количество чисел должно быть положительным.")
else:
    numbers = []
    for _ in range(n):
        numbers.append(float(input("Введите число: ")))

    maximum = numbers[0]
    for i in range(1, n):
        if numbers[i] > maximum:
            maximum = numbers[i]

    print("Максимальное число:", maximum)
